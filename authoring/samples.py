"""只构建随附教学样稿，绝不读取用户运行记录。"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

here=Path(__file__).resolve().parent
web=here.parent/"learn"
app=web/"studio"
out=web/"examples"
out.mkdir(exist_ok=True)
samples=[]
for key, name in (("news","AI 编辑部"),("launch","产品试用"),("books","社区换书会")):
    with tempfile.TemporaryDirectory() as tmp:
        args=[] if key=="news" else ["--brief",str(app/("brief.json" if key=="books" else "launch.json"))]
        subprocess.run([sys.executable,str(app/"studio.py"),"start",*args],cwd=tmp,check=True)
        folder,=Path(tmp,"runs").glob("*/v1")
        def read(path):
            return (folder/path).read_text(encoding="utf-8")
        data={"key":key,"title":name,"draft":json.loads(read("draft.json")),
              "plan":json.loads(read("plan.json")),"research":read("research.md"),
              "video":read("script.md"),"review":read("review.md"),"srt":read("subtitles.srt"),
              "publish":{p.stem:read(p.relative_to(folder)) for p in sorted((folder/"publish").glob("*.md"))}}
        samples.append(data)
        for path in (folder/"covers").glob("*.png"):
            (out/(key+"-"+path.name)).write_bytes(path.read_bytes())
        with ZipFile(out/(key+".zip"),"w",ZIP_DEFLATED) as z:
            for path in sorted(folder.rglob("*")):
                if path.is_file():
                    z.write(path,key+"/"+path.relative_to(folder).as_posix())
(here/"samples.json").write_text(json.dumps(samples,ensure_ascii=False,indent=2)+"\n")
