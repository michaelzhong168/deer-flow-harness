"""人工检查本地文件后，凭本次预览的摘要打包。不会发布。"""
import argparse
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from desk import render


def save(folder, brief, draft):
    data = render(brief, draft)
    data["input.json"] = json.dumps(brief, ensure_ascii=False, indent=2)
    data["draft.json"] = json.dumps(draft, ensure_ascii=False, indent=2)
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=False)
    for name, content in data.items():
        (folder / name).write_bytes(content.encode("utf-8"))


def inspect(folder):
    folder = Path(folder)
    raw = {k: (folder / k).read_bytes() for k in ("input.json", "draft.json")}
    data = render(json.loads(raw["input.json"]), json.loads(raw["draft.json"]))
    for name, content in data.items():
        raw[name] = (folder / name).read_bytes()
        if raw[name] != content.encode():
            raise ValueError("文件与结构化稿不一致，请另存修订版")
    token = hashlib.sha256()
    for name, blob in sorted(raw.items()):
        token.update(name.encode() + hashlib.sha256(blob).digest())
    return token.hexdigest()[:16], raw


def approve(folder, code):
    expected, files = inspect(folder)
    if code != expected:
        raise ValueError("版本改变或确认码有误，请重新阅读")
    target = Path(folder) / ("reviewed-" + code + ".zip")
    with ZipFile(target, "x", ZIP_DEFLATED) as out:
        for name, blob in files.items():
            out.writestr(name, blob)
        out.writestr("REVIEW.txt", "编辑复核记录 " + code + "，仅本地归档，未发布。")
    return target


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path)
    p.add_argument("--approve")
    p.add_argument("--revise", type=Path)
    a = p.parse_args()
    if a.revise:
        original = json.loads((a.folder / "input.json").read_bytes())
        save(a.revise, original, json.loads((a.folder / "edited.json").read_bytes()))
        print("新版本", a.revise)
    elif a.approve:
        print(approve(a.folder, a.approve))
    else:
        code, files = inspect(a.folder)
        for name, blob in files.items():
            if name.endswith(".md"):
                print(blob.decode())
        print("请核对原始来源、语义和 cover.html，再决定是否使用 --approve", code)
