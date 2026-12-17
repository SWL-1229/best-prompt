"""Local, opt-in presentation settings. No project files or free-form text."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys
import tempfile

FORMAT = "best-prompt/16"
KEYS = {
    "length": ("brief", "regular", "detailed"),
    "style": ("example", "principle", "visual"),
    "options": ("auto", "off", "guided"),
    "quiz": ("ask", "off", "practice"),
    "layout": ("auto", "table", "list", "prose"),
    "terms": ("plain", "bilingual", "technical"),
    "order": ("result", "reason"),
    "tone": ("natural", "formal", "casual"),
}
NOTES = ("length", "terms", "depth", "followup", "routes", "handoff", "evidence", "other")
LIMIT = 4096


def check(condition):
    if not condition:
        raise ValueError("设置路径或内容不符合格式，未修改。")


def unique(pairs):
    obj = dict(pairs)
    check(len(obj) == len(pairs))
    return obj


def inspect(path, directory=False):
    try:
        info = path.lstat()
    except FileNotFoundError:
        return False
    check(not (getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT))
    if directory:
        check(stat.S_ISDIR(info.st_mode))
    else:
        check(stat.S_ISREG(info.st_mode) and info.st_nlink == 1 and info.st_size <= LIMIT)
    return True


def read(path):
    scope = path.stem
    if not inspect(path):
        return None
    with path.open("rb") as f:
        raw = f.read(LIMIT + 1)
    check(len(raw) <= LIMIT)
    data = json.loads(raw.decode("utf-8"), object_pairs_hook=unique)
    check(type(data) is dict and set(data) == {"format", "scope", "enabled", "preferences", "notes"})
    check(data["format"] == FORMAT and data["scope"] == scope and (type(data["enabled"]) is bool or data["enabled"] is None))
    prefs, notes = data["preferences"], data["notes"]
    check(type(prefs) is dict and all(k in KEYS and v in KEYS[k] for k, v in prefs.items()))
    check(type(notes) is list and len(notes) <= 3 and all(n in NOTES for n in notes))
    check(len(set(notes)) == len(notes))
    return data


def write(path, data):
    root = path.parent
    root.mkdir(exist_ok=True, mode=0o700)
    inspect(root, True)
    inspect(path)
    fd, tmp = tempfile.mkstemp(dir=str(root), prefix=".write-")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, sort_keys=True)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
        check(read(path) == data)
    finally:
        Path(tmp).unlink(missing_ok=True)


def run():
    cli = argparse.ArgumentParser(description=__doc__)
    sub = cli.add_subparsers(dest="action", required=True)
    sub.add_parser("size")
    for name in ("show", "set", "forget", "pause", "resume", "clear", "note", "clear-notes"):
        p = sub.add_parser(name)
        g = p.add_mutually_exclusive_group(required=name != "show")
        g.add_argument("--here", action="store_true")
        g.add_argument("--global", dest="shared", action="store_true")
        if name in ("set", "forget"):
            p.add_argument("key", choices=KEYS)
        if name == "set":
            p.add_argument("value")
        if name == "note":
            p.add_argument("topic", choices=NOTES)
    a = cli.parse_args()
    act = a.action
    if act == "size":
        body = (Path(__file__).resolve().parents[1] / "SKILL.md").read_text(encoding="utf-8").split("---", 2)[2]
        n = len(re.sub(r"\s", "", body))
        print(n, "/ 2800")
        return int(n > 2800)

    root = Path.home() / ".best-prompt-v1"
    inspect(root, True)
    digest = hashlib.sha256(os.fsencode(os.path.normcase(str(Path.cwd().resolve())))).hexdigest()
    local = root / ("project-" + digest + ".json")
    shared = root / "global.json"
    path = local if a.here or (not a.shared and inspect(local)) else shared
    data = read(path)
    if act == "show":
        if not (a.here or a.shared) and data and data["enabled"] is None:
            data, path = read(shared), shared
        if data is None:
            print('{"enabled":false}')
        else:
            view = {"scope": "here" if path == local else "global", "enabled": bool(data["enabled"])}
            if data["enabled"] or a.here or a.shared:
                view["preferences"] = data["preferences"]
            if a.here or a.shared:
                view["notes"] = data["notes"]
            print(json.dumps(view, ensure_ascii=False))
        return 0
    if act == "clear":
        if data is not None:
            path.unlink()
            check(read(path) is None)
        print("已清空所选范围。")
        return 0
    if data is None:
        if act not in ("set", "note", "pause"):
            cli.error("所选范围尚无设置。")
        data = dict(format=FORMAT, scope=path.stem, enabled=None, preferences={}, notes=[])
    prefs, notes = data["preferences"], data["notes"]
    if act == "set":
        if a.value not in KEYS[a.key]:
            cli.error("有效值 " + " / ".join(KEYS[a.key]))
        prefs[a.key] = a.value
        data["enabled"] = True
    elif act == "forget":
        if a.key not in prefs:
            cli.error("所选范围没有这项偏好。")
        del prefs[a.key]
    elif act == "note":
        if a.topic in notes:
            print("已有同类意见，未重复计数。")
            return 0
        if len(notes) >= 3:
            cli.error("已有三类意见，未增加。")
        notes.append(a.topic)
    elif act == "clear-notes":
        notes.clear()
    else:
        data["enabled"] = act == "resume"
    write(path, data)
    print("已保存并复核", path)
    if act == "note" and len(notes) == 3:
        print("已有三类意见，可一并回顾。")
    return 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    try:
        sys.exit(run())
    except (OSError, ValueError, RecursionError, RuntimeError) as exc:
        print("未完成设置操作，请检查文件格式和权限。", type(exc).__name__, file=sys.stderr)
        sys.exit(1)
