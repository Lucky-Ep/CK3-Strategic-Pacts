"""Read CK3 pact observations from debug.log. No game writes or network calls."""
import argparse
import json
import os
from pathlib import Path
import re
import sys
import time
from uuid import uuid4

from pact_paths import preferences, user_folder

CHUNK = 64 * 1024
MARKER = re.compile(
    r"^\[(\d\d:\d\d:\d\d)\]\[D\]\[[^]]+\]: file: common/scripted_effects/"
    r"(sc_snapshot|sc_assessment)\.txt line: \d+ [^\r\n]*?: (SC SNAPSHOT V1 BEGIN|SC SNAPSHOT V1 END|SC ASSESS)$")
DATE = re.compile(r"^\[[^]]+\]\[D\]\[[^]]+\]: (?:file: .*?: |DATE: yes - )?(\d{3,4}\.\d{1,2}\.\d{1,2})$")
CHAR = re.compile(r"(.{1,240}) \(Internal ID: (\d+)(?: - Historical ID [^)]*)?\)")
TITLE = re.compile(r"(.{1,240}) \(Internal ID: \d+ - Internal Key: ([cdkeh]_[\w-]+)\)")
PHASES = {0:"partner", 1:"terms", 2:"support", 3:"verify", 4:"review", 5:"negotiate", 6:"compose", 7:"revision", 8:"quote"}
MODES = {0:"area", 1:"holder", 2:"region"}
PROFILE = ("owner_gold owner_army owner_dread opinion agent_gold agent_army boldness "
           "greed honor rationality fear allied family_link vassal fighting").split()
TERMS = "code reward credit intent options solo help potential needed enemy_power combined score".split()
MEMORIES = "child parent spouse kin prison revoked default grant helped paid".split()
SOCIAL = "income direct identity trust history".split() + ["mem_"+key for key in MEMORIES]
PARTS = "affinity leverage temper interest risk payoff manners funding hired net_fee effective allowed".split()
FIELDS = set(SOCIAL + PARTS + ["round","opponent","debug_ui"] + PROFILE + TERMS + "phase mode stamp ticket budget remaining treasury owner agent owner_title agent_title area geo hunt "
             "subject avoid goal enemy total times due paid".split())


def number(value):
    if not re.fullmatch(r"-?\d{1,12}(?:\.\d{1,6})?", value):
        raise ValueError("bad number")
    n = float(value)
    return int(n) if n.is_integer() else n


def entity(text, pattern):
    match = pattern.fullmatch(text)
    if not match or not match[1].isprintable():
        raise ValueError("unrecognized scope")
    name, key = match.groups()
    if pattern is CHAR:
        key = int(key)
        if not 0 < key < 4294967295:
            raise ValueError("unset character")
    return {"id":key, "name":name}


def snapshot(data, legacy):
    phase = "legacy_assessment" if legacy else PHASES[number(data["phase"])]
    out = {"phase":phase, "owner":entity(data["owner"], CHAR), "agent":entity(data["agent"], CHAR)}
    if out["agent"]["id"] == out["owner"]["id"]:
        raise ValueError("same partner")
    if not legacy:
        # Only an explicit game flag opens diagnostics. Never infer from debug.log.
        out["debug_ui"] = bool(re.fullmatch(r"1(?:\.0+)?", data.get("debug_ui", "")))
        profile = {k:number(data[k]) for k in PROFILE}
        for k in ("allied", "family_link", "vassal", "fighting"):
            if profile[k] not in (0, 1):
                raise ValueError("bad status")
        if profile["fear"] not in (0, 1, 2) or not -100 <= profile["opinion"] <= 100:
            raise ValueError("bad relationship")
        for k in SOCIAL:
            if k in data:
                profile[k]=number(data[k])
        out["profile"] = profile
        for k in ("owner", "agent"):
            if k+"_title" in data:
                out[k]["title"] = entity(data[k+"_title"], TITLE)
    if not legacy and "treasury" in data:
        treasury=number(data["treasury"])
        if treasury not in (0,1):
            raise ValueError("invalid treasury flag")
        out["profile"]["treasury"]=treasury
    if phase in ("compose","negotiate","quote"):
        for field in ("ticket","stamp"):
            n=number(data[field])
            if type(n) is not int or not 100000<=n<=999999:
                raise ValueError("invalid negotiation ticket")
            out[field]=n
    if phase=="quote":
        out["round"]=number(data["round"])
        if type(out["round"]) is not int or not 1<=out["round"]<=6:
            raise ValueError("invalid round")
    if phase=="compose":
        code=number(data["code"])
        if type(code) is not int or code<=0:
            raise ValueError("invalid draft")
        out["assessment"]={"code":code}
        return out
    if phase == "partner":
        return out
    values = {k:number(data[k]) for k in TERMS}
    if not (isinstance(values["code"], int) and values["code"] > 0
            and isinstance(values["options"], int) and values["options"] >= 0
            and values["intent"] in (0,1) and values["credit"] in (0,1)):
        raise ValueError("invalid assessment")
    for key in ["budget","remaining"]+PARTS:
        if key in data:
            values[key]=number(data[key])
    if phase=="quote":
        if "income" not in out["profile"] or not all(k in values for k in PARTS) or values["allowed"] not in (0,1):
            raise ValueError("missing verdict")
        values["known"]=int("opponent" in data)
    if phase == "review":
        out["ledger"] = {k:number(data[k]) for k in ("total", "times", "due", "paid")}
    if values["options"]:
        out["sample"] = {"defender":entity(data["enemy"], CHAR), "title":entity(data["goal"], TITLE)}
    mode = MODES[number(data.get("mode","0") if legacy else data["mode"])]
    area = entity(data["area"], TITLE)
    if legacy and ("geo" in data or "hunt" in data):
        mode = "region" if "geo" in data else "holder"
    target = {"mode":mode}
    if mode == "region":
        # No guessing from the anchor county if the engine omits the region key.
        keys = set(re.findall(r"\bworld_[a-z0-9_]+\b", data.get("geo", "")))
        target.update(anchor=area, id=next(iter(keys)) if len(keys) == 1 else None)
    elif mode == "holder":
        if area != entity(data["hunt"], TITLE):
            raise ValueError("mismatched title")
        target.update(area)
        if "subject" in data:
            target["holder"] = entity(data["subject"], CHAR)
    else:
        if "geo" in data or "hunt" in data or area["id"][0] not in "dkeh":
            raise ValueError("ambiguous area")
        target.update(area)
    out.update(target=target, assessment=values)
    if "avoid" in data:
        out["avoid"] = entity(data["avoid"], TITLE)
    return out


class Frames:
    """Only emit complete, bounded frames. Historic SC ASSESS requires explicit replay."""
    def __init__(self, replay=False, controls=False):
        self.replay = replay
        self.controls = controls
        self.pending = b""
        self.frame = None
        self.dropped = 0

    def discard(self):
        if self.frame is not None:
            self.dropped += 1
        self.frame = None

    def feed(self, chunk):
        lines = (self.pending + chunk).split(b"\n")
        self.pending = lines.pop()
        for raw in lines:
            try:
                line = raw.rstrip(b"\r").decode("utf-8")
                item = self.line(line)
                if item is not None:
                    yield item
            except (KeyError, ValueError):
                self.discard()
        if len(self.pending) > CHUNK:
            self.discard()
            self.pending = b""

    def line(self, line):
        if self.controls and line.startswith("["):
            if "][gameapplication.cpp:" in line and "Setting idler " in line:
                self.discard()
                return {"phase":"reset"}
            if "]: file: common/scripted_effects/sc_dialogue.txt " in line:
                if line.endswith(": SC AI CLOSED"):
                    return {"phase":"closed"}
                if line.endswith(": SC AI RECALL"):
                    return {"phase":"recall"}
                if line.endswith(": SC AI RECEIVED"):
                    return {"phase":"received"}
        marker = MARKER.fullmatch(line) if line.startswith("[") else None
        if marker:
            clock, source, tag = marker.groups()
            if tag.endswith("END"):
                if self.frame is not None and not self.legacy and source == "sc_snapshot":
                    return self.finish()
                self.discard()
                return
            self.discard()
            self.legacy = tag == "SC ASSESS"
            if (self.legacy and (not self.replay or source != "sc_assessment")
                    or not self.legacy and source != "sc_snapshot"):
                return
            self.frame, self.clock, self.date = {}, clock, None
            self.remaining = CHUNK
            return
        if self.frame is None:
            return
        self.remaining -= len(line)+1
        if self.remaining < 0:
            self.discard()
            return
        if self.legacy and not line and "score" in self.frame:
            return self.finish()
        if line.startswith("["):
            date = DATE.fullmatch(line)
            if date:
                self.date = date[1]
            elif self.legacy and self.frame:
                self.discard()
            return
        if line.startswith("sc_"):
            key, _, value = line[3:].partition(": ")
            if key in FIELDS:
                if key in self.frame:
                    raise ValueError("duplicate field")
                self.frame[key] = value.split("\x15", 1)[0].strip()

    def finish(self):
        result = snapshot(self.frame, self.legacy)
        result["log_time"] = self.clock
        if self.date:
            result["game_date"] = self.date
        self.frame = None
        return result


class Tail:
    """Start at EOF. Never join observations across a missing, replaced or truncated log."""
    def __init__(self, path, controls=False):
        self.controls = controls
        self.path = path
        self.identity = None
        self.reset()
        try:
            with path.open("rb") as f:
                self.identity = self.file_id(f)
                self.offset = f.seek(0, 2)
                self.guard = self.suffix(f)
        except FileNotFoundError:
            pass

    @staticmethod
    def file_id(f):
        stat = os.fstat(f.fileno())
        return stat.st_dev, stat.st_ino

    def reset(self):
        self.frames, self.guard, self.offset = Frames(controls=self.controls), b"", 0
        self.session = uuid4().hex

    def suffix(self, f):
        start = max(0, self.offset-96)
        f.seek(start)
        return f.read(self.offset-start)

    def poll(self):
        try:
            with self.path.open("rb") as f:
                identity = self.file_id(f)
                if (identity != self.identity or os.fstat(f.fileno()).st_size < self.offset
                        or self.suffix(f) != self.guard):
                    self.reset()
                    self.identity = identity
                f.seek(self.offset)
                chunk = f.read(CHUNK)
                self.offset += len(chunk)
                self.guard = (self.guard + chunk)[-96:]
        except FileNotFoundError:
            if self.identity is not None:
                self.identity = None
                self.reset()
            return []
        return list(self.frames.feed(chunk))


def emit(item, source, session, serial):
    envelope = {"source":source, "observation":f"{session}-{serial}", "data":item}
    print(json.dumps(envelope, ensure_ascii=False, separators=(",",":")), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--log", type=Path)
    parser.add_argument("--replay", action="store_true", help="offline replay, including old SC ASSESS blocks")
    args = parser.parse_args()
    if args.log is None:
        root = user_folder(preferences())
        if not root:
            parser.error("Select a CK3 log with --log")
        args.log = root / "logs/debug.log"
    sys.stdout.reconfigure(encoding="utf-8")
    serial = 0
    if args.replay:
        frames, session = Frames(replay=True), uuid4().hex
        with args.log.open("rb") as f:
            for chunk in iter(lambda: f.read(CHUNK), b""):
                for item in frames.feed(chunk):
                    serial += 1
                    emit(item, "replay", session, serial)
        frames.discard()
        print(f"replayed={serial} dropped={frames.dropped}", file=sys.stderr)
        return
    tail = Tail(args.log)
    print(f"Listening for new pact events in {args.log}", file=sys.stderr)
    try:
        while True:
            try:
                dropped = tail.frames.dropped
                for item in tail.poll():
                    serial += 1
                    emit(item, "live_log", tail.session, serial)
                if tail.frames.dropped > dropped:
                    print("Skipped incomplete or invalid pact data", file=sys.stderr)
            except PermissionError:
                print("Waiting for log access", file=sys.stderr)
                time.sleep(1)
            time.sleep(0.15)
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
