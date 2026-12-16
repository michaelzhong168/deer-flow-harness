"""只归档已经预览过的字节，不在批准时重新生成文案或配图。"""
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED


def digest(files):
    manifest = {n: hashlib.sha256(b).hexdigest() for n,b in files.items()}
    return json.dumps(manifest,sort_keys=True,indent=2).encode()


def save(folder, files):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=False)
    for name, data in files.items():
        path = folder / name
        path.parent.mkdir(exist_ok=True)
        path.write_bytes(data)
    manifest = digest(files)
    (folder / "manifest.json").write_bytes(manifest)
    return hashlib.sha256(manifest).hexdigest()


def inspect(folder, fingerprint):
    folder = Path(folder)
    manifest = (folder/"manifest.json").read_bytes()
    if hashlib.sha256(manifest).hexdigest() != fingerprint:
        raise ValueError("清单与检查点不符")
    files = {name:(folder/name).read_bytes() for name in json.loads(manifest)}
    if digest(files) != manifest:
        raise ValueError("待审原件已改变，请恢复后再操作")
    return files | {"manifest.json":manifest}


def approve(folder, fingerprint, code):
    if code != fingerprint[:16]:
        raise ValueError("版本确认码有误")
    files = inspect(folder, fingerprint)
    target = Path(folder) / ("reviewed-" + code + ".zip")
    with ZipFile(target, "x", ZIP_DEFLATED) as out:
        for name, blob in files.items():
            out.writestr(name, blob)
        out.writestr("REVIEW.txt", "编辑复核记录 " + code + "，仅本地归档，未发布。")
    return target
