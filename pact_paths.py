"""Find CK3 data independently of the location of the companion or mod."""
import ctypes
import json
import os
from pathlib import Path
import re
import subprocess
import sys

PACKAGE = Path(__file__).resolve().parent.parent
RELATIVE = Path("Paradox Interactive/Crusader Kings III")


def settings_file():
    return Path(os.environ["LOCALAPPDATA"]) / "CK3StrategicPacts/settings.json"


def preferences():
    try:
        data = json.loads(settings_file().read_text(encoding="utf-8"))
        if isinstance(data, dict):
            return {k:v for k,v in data.items() if isinstance(v,str) and "\0" not in v
                    and k in ("user_dir","game_dir","provider","overlay")}
    except (KeyError, OSError, ValueError):
        pass
    return {}


def documents():
    if sys.platform == "win32":
        # CSIDL_PERSONAL respects Documents redirection, including OneDrive.
        path = ctypes.create_unicode_buffer(260)
        if ctypes.windll.shell32.SHGetFolderPathW(None, 5, None, 0, path) == 0 and path.value:
            yield Path(path.value)
    yield Path.home() / "Documents"
    for key in ("OneDrive","OneDriveConsumer","OneDriveCommercial"):
        if os.getenv(key):
            yield Path(os.environ[key]) / "Documents"


def user_valid(path):
    # A Workshop subscription can exist without a local mod directory.
    return bool(path and path.is_absolute() and (path/"logs").is_dir() and
                (any((path/name).is_file() for name in ("pdx_settings.txt", "dlc_load.json",
                                                       "launcher-v2.sqlite", "game_data.json"))
                 or ((path/"save games").is_dir() and (path/"logs/debug.log").is_file())))


def user_folder(saved):
    explicit = os.getenv("CK3_USER_DIR") or saved.get("user_dir")
    if explicit:
        return Path(explicit)  # Show stale paths for repair. Never silently switch profiles.
    parent = PACKAGE.parent
    adjacent = parent.parent if parent.name.casefold() == "mod" else parent
    candidates = [adjacent, *(base/RELATIVE for base in documents())]
    found = {p.resolve() for p in candidates if user_valid(p)}
    return found.pop() if len(found)==1 else None


def steam_roots():
    if sys.platform == "win32":
        import winreg
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam") as key:
                yield Path(winreg.QueryValueEx(key,"SteamPath")[0])
        except OSError:
            pass
    for name in ("ProgramFiles(x86)", "ProgramFiles"):
        if os.getenv(name):
            yield Path(os.environ[name])/"Steam"


def installations(saved, fallback):
    explicit = os.getenv("CK3_GAME_DIR") or saved.get("game_dir")
    if explicit:
        yield Path(explicit)
        return
    subdir = "common/Crusader Kings III/game"
    for parent in PACKAGE.parents:
        if parent.name.casefold()=="steamapps":
            yield parent/subdir
    for steam in dict.fromkeys(steam_roots()):
        yield steam/"steamapps"/subdir
        try:
            text = (steam/"steamapps/libraryfolders.vdf").read_text(encoding="utf-8-sig")
        except (OSError, UnicodeError):
            continue
        for match in re.finditer(r'(?im)^\s*"path"\s*"([^"\n\r\0]+)"', text):
            library = Path(match[1].replace("\\\\", "\\"))
            if library.is_absolute():
                yield library/"steamapps"/subdir
    yield fallback


# A visible, per-user Windows Startup Apps entry. Only set by the settings UI.
RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
APP_NAME = "CK3 Strategic Pacts"


def login_command():
    python = Path(sys.executable).with_name("pythonw.exe")
    script = PACKAGE/"tools/pact_window.py"
    return subprocess.list2cmdline([str(python), "-B", "-X", "utf8", str(script), "--listen"])


def login_state():
    if sys.platform != "win32":
        return "off"
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY) as key:
            value, kind = winreg.QueryValueEx(key, APP_NAME)
    except FileNotFoundError:
        return "off"
    except OSError:
        return "unavailable"
    if kind != winreg.REG_SZ or not re.fullmatch(
            r'(?i)"?[^"]+\\pythonw\.exe"? -B -X utf8 "?[^"]+\\tools\\pact_window\.py"? --listen', value):
        return "unavailable"
    return "on" if value == login_command() else "moved"


def set_login(enable):
    import winreg
    state = login_state()
    if state == "unavailable":
        raise OSError("Startup entry unavailable")
    if enable:
        if state=="moved":
            raise OSError("Another installation owns this entry")
        command = login_command()
        if len(command)>259 or not Path(sys.executable).with_name("pythonw.exe").is_file():
            raise OSError("Invalid pythonw path or startup command too long")
        with winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_SET_VALUE) as key:
            winreg.SetValueEx(key, APP_NAME, 0, winreg.REG_SZ, command)
    elif state != "off":
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_SET_VALUE) as key:
            winreg.DeleteValue(key, APP_NAME)
