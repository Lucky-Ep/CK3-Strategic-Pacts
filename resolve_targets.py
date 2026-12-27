"""Ground a place/name slot in local CK3 data. Never opens saves or runs game code."""
import argparse
import json
from pathlib import Path
import re
import unicodedata

DEFAULT = Path("C:/Program Files (x86)/Steam/steamapps/common/Crusader Kings III/game")
HINTS = {"world_middle_east_persia":"含呼罗珊等地", "world_persia":"波斯核心区",
         "world_asia":"含东南亚及东北亚", "world_asia_east":"中华、日本、高丽、撒合辇北海道"}
EN_HINTS = {"world_middle_east_persia":"including Khorasan", "world_persia":"Persian heartland",
            "world_asia":"including Southeast and Northeast Asia",
            "world_asia_east":"China, Japan, Korea and Sakhalin–Hokkaido"}
WORLD = re.compile(r"^(world_\w+)\s*=\s*\{", re.M)
LOC = re.compile(r'^[ \t]*([\w-]+):\d*[ \t]*"([^"\r\n]*)"', re.M)
TIERS = {"c":"county", "d":"duchy", "k":"kingdom", "e":"empire", "h":"hegemony"}
SUFFIX = {"c":("伯爵领","伯国"), "d":("公爵领","公国"), "k":("王国",),
          "e":("帝国",), "h":("霸权",)}



def keys(folder, pattern):
    return {key for path in folder.glob("*.txt")
            for key in pattern.findall(path.read_text(encoding="utf-8-sig"))}


def title_parents(folder):
    """Static hierarchy hints only. A running game's de jure map may differ."""
    token = re.compile(r'#[^\n]*|"[^"\n]*"|\b([cdkeh]_[\w-]+)\s*=\s*\{|[{}]')
    parents = {}
    for path in sorted(folder.glob("*.txt")):
        stack = []
        for item in token.finditer(path.read_text(encoding="utf-8-sig")):
            if item[0] == "}":
                stack.pop()
            elif item[0].endswith("{") and not item[0].startswith(("#", '"')):
                key = item[1]
                if key and (not stack or stack[-1]):
                    parents[key] = stack[-1] if stack else None
                stack.append(key)
        if stack:
            raise ValueError(f"Unbalanced title definitions in {path}")
    return parents


def names(folder, wanted):
    found = {}
    for path in sorted(folder.rglob("*.yml")):
        if not any(part in path.name for part in ("titles_l_", "regions_l_", "religion_",
                "rites_l_", "silk_road_l_", "cultures_l_", "dynasty_names_l_",
                "dynasty_title_names_l_", "house_name_l_", "historical_characters_l_", "character_names_l_")):
            continue
        found.update(LOC.findall(path.read_text(encoding="utf-8-sig", errors="replace")))
    # Resolve simple nested localization references. Leave dynamic text to CK3.
    ref = re.compile(r"\$([\w-]+)\$")
    resolved = {}
    for key in wanted:
        name = found.get(key, "")
        for _ in range(5):
            if "$" not in name or len(name) > 200:
                break
            name = ref.sub(lambda m: found.get(m[1], m[0]), name)
        if name and not any(x in name for x in "$[]"):
            resolved[key] = name
    return resolved


def normalize(text):
    return " ".join(unicodedata.normalize("NFKC", text).casefold().split())


def catalog(game):
    parents = title_parents(game/"common/landed_titles")
    titles = set(parents)
    regions = {k for k in keys(game/"map_data/geographical_regions", WORLD)
               if not k.startswith(("world_innovation_", "world_horse_"))}
    if not titles or not regions:
        raise ValueError("找不到头衔或地理区定义，请用 --game 指向 CK3 的 game 目录")
    zh, en = (names(game/"localization"/lang, titles | regions)
              for lang in ("simp_chinese", "english"))
    if not (zh or en):
        raise ValueError("No supported CK3 localization found")
    for key in sorted(titles | (regions & (zh.keys() | en.keys()))):
        tier = key[0]
        kind = TIERS.get(tier, "region")
        modes = ["region"] if key in regions else (
            ["area", "holder"] if tier in "dke" else ["holder"])
        row = {"id":key, "zh":zh.get(key), "en":en.get(key), "tier":kind, "modes":modes}
        if parents.get(key):
            row["base_parent"] = parents[key]
        if key in HINTS:
            row["hint"] = HINTS[key]
        yield row


def aliases(row):
    yield row["id"]
    # The 1066 campaign calls this title 夏 in scopes and 西夏 in conversation.
    if row["id"]=="k_xia":
        yield from ("西夏","西夏王国","夏国","Western Xia","Kingdom of Western Xia","Xi Xia")
    for lang in ("zh", "en"):
        if row.get(lang):
            yield row[lang]
    if row["tier"] == "region":
        return
    tier = row["id"][0]
    if row["zh"]:
        endings = SUFFIX[tier]
        base = next((row["zh"][:-len(s)] for s in endings if row["zh"].endswith(s)), row["zh"])
        if base:
            yield base
            for s in endings:
                yield base + s
    if row["en"]:
        yield row["tier"] + " of " + row["en"]


def resolve(rows, query, mode=None, limit=6, tier=None):
    """Resolve a model's name slot, optionally narrowed by intent and title tier."""
    if tier is not None and tier not in TIERS.values():
        raise ValueError("Invalid title tier")
    if mode not in (None, "area", "holder", "region") or not 1 <= limit <= 12:
        raise ValueError("Invalid mode or limit")
    q = normalize(query)
    q = q.removeprefix("the ")
    if mode in (None, "area") and q.startswith("de jure "):
        mode, q = "area", q[8:].removeprefix("the ")
    if mode in (None, "holder"):
        q = q.removeprefix("holder of ").removeprefix("the ")
        for form, rank in (("king","kingdom"), ("queen","kingdom"), ("emperor","empire"),
                           ("empress","empire"), ("duke","duchy"), ("duchess","duchy"),
                           ("count","county"), ("countess","county")):
            if q.startswith(form+" of ") and tier in (None, rank):
                mode, tier, q = "holder", rank, q[len(form)+4:]
                break
    # Accept unambiguous short forms without trying to parse a whole conversation.
    if q.startswith("法理") and mode in (None, "area"):
        mode, q = "area", q[2:].strip()
    if mode in (None, "holder"):
        for suffix, rank in (("国王","kingdom"), ("皇帝","empire"), ("公爵","duchy"), ("伯爵","county")):
            if q.endswith(suffix) and tier in (None, rank):
                mode, tier, q = "holder", rank, q[:-len(suffix)].strip()
                break
    matches = []
    for row in rows:
        if tier and tier != row["tier"]:
            continue
        if mode and mode not in row["modes"]:
            continue
        if q and any(q == normalize(a) for a in aliases(row)):
            matches.append(dict(row, modes=[mode]) if mode else row)
    count = sum(len(r["modes"]) for r in matches)
    return {"status":"unknown" if not count else "candidate" if count == 1 else "clarify",
            "total":len(matches), "candidates":matches[:limit]}


def validate_choice(result, key, mode):
    """Only resolve an explicit selection among returned options. Still needs game confirmation."""
    if not any(r["id"] == key and mode in r["modes"] for r in result["candidates"]):
        raise ValueError("目标不在本次候选内")
    return {"mode":mode, "id":key}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("queries", nargs="+")
    parser.add_argument("--game", type=Path, default=DEFAULT)
    parser.add_argument("--mode", choices=("area","holder","region"))
    parser.add_argument("--tier", choices=tuple(TIERS.values()))
    parser.add_argument("--limit", type=int, choices=range(1,13), default=6)
    args = parser.parse_args()
    try:
        entries = list(catalog(args.game))
    except ValueError as exc:
        parser.error(str(exc))
    for query in args.queries:
        print(json.dumps(resolve(entries, query, args.mode, args.limit, args.tier), ensure_ascii=False))
