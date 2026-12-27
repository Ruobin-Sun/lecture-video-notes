"""Local inventory, protected snapshots, verified ZIP backups and immutable checkpoints."""
import argparse, hashlib, json, os, stat, tempfile, zipfile
from datetime import datetime, timezone
from pathlib import Path

def sha(f):
    h=hashlib.sha256()
    with f.open("rb") as stream:
        for block in iter(lambda:stream.read(1024*1024),b""):
            h.update(block)
    return h.hexdigest()

def inside(root,rel):
    if not rel or Path(rel).anchor or ".." in Path(rel).parts or ":" in str(rel):
        raise ValueError("expected a relative path inside the course")
    f=root
    for part in Path(rel).parts:
        f=f/part
        if f.is_symlink() or (f.exists() and getattr(f.lstat(),"st_file_attributes",0)&stat.FILE_ATTRIBUTE_REPARSE_POINT):
            raise ValueError("linked path: "+str(rel))
    f.resolve().relative_to(root)
    return f

def digest(root,files):
    return {str(x):sha(inside(root,x)) for x in files}

def inventory(root):
    items=[]
    for parent,dirs,files in os.walk(root,followlinks=False):
        dirs[:]=sorted(x for x in dirs if x not in (".git",".venv","node_modules","__pycache__","Backups","Checkpoints")
                      and not (Path(parent)/x).is_symlink() and not getattr((Path(parent)/x).lstat(),"st_file_attributes",0)&stat.FILE_ATTRIBUTE_REPARSE_POINT)
        for name in sorted(files):
            f=Path(parent)/name
            if f.is_symlink() or not f.is_file():
                continue
            items.append({"path":f.relative_to(root).as_posix(),"bytes":f.stat().st_size,"kind":f.suffix.lower()})
    return items

def backup(root,notes,files):
    folder=inside(root,Path(notes)/"Assets/Backups")
    folder.mkdir(parents=True,exist_ok=True)
    expected=digest(root,files)
    out=folder/datetime.now(timezone.utc).strftime("before-%Y%m%dT%H%M%S%fZ.zip")
    with zipfile.ZipFile(out,"x",zipfile.ZIP_DEFLATED) as z:
        for name in files:
            z.write(inside(root,name),Path(name).as_posix())
    with zipfile.ZipFile(out) as z:
        for n,h in expected.items():
            if hashlib.sha256(z.read(Path(n).as_posix())).hexdigest()!=h:
                raise RuntimeError("backup mismatch")
    return {"zip":out.relative_to(root).as_posix(),"sha256":sha(out),"protected":expected}

def save(root,notes,meta,files):
    for key in ("lecture","version","stage","next","sources","subtitles","frames","examples_pending","issues","complete"):
        if key not in meta:
            raise ValueError("missing "+key)
    if not isinstance(meta["lecture"],str) or not meta["lecture"].strip() or type(meta["complete"]) is not bool:
        raise ValueError("use a string id and boolean complete")
    if not files:
        raise ValueError("track inputs and outputs")
    record=dict(meta,schema="lvn1",hashes=digest(root,files))
    folder=inside(root,Path(notes)/"Assets/Checkpoints")
    folder.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=folder,delete=False,mode="w",encoding="utf-8",suffix=".part") as f:
        json.dump(record,f,ensure_ascii=False,indent=2)
        f.flush()
        os.fsync(f.fileno())
    out=folder/(datetime.now(timezone.utc).strftime("lvn-%Y%m%dT%H%M%S%fZ-")+Path(f.name).stem+".json")
    os.replace(f.name,out)
    return {"saved":out.relative_to(root).as_posix()}

def changes(root,hashes):
    changed=[]
    for n,h in hashes.items():
        f=inside(root,n)
        if not f.is_file() or sha(f)!=h:
            changed.append(n)
    return changed

def resume(root,notes):
    folder=inside(root,Path(notes)/"Assets/Checkpoints")
    latest={}
    errors=[]
    for f in sorted(folder.glob("lvn-*.json"),reverse=True):
        try:
            x=json.loads(f.read_text(encoding="utf-8-sig"))
            if x["schema"]!="lvn1" or not x["hashes"]:
                raise ValueError("schema")
            key=x["lecture"]
            if key in latest:
                continue
            diff=changes(root,x["hashes"])
            latest[key]={"checkpoint":f.name,"changed":diff,"record":x,
                         "action":"review-changes" if diff else "reuse" if x["complete"] else "continue"}
        except (ValueError,TypeError,KeyError,OSError,AttributeError) as e:
            errors.append([f.name,str(e)])
    return {"lectures":latest,"unreadable":errors}

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("root",type=Path)
    p.add_argument("--notes",default="Lecture-Notes")
    sub=p.add_subparsers(dest="op",required=True)
    for cmd in ("inventory","resume","backup","protect","check","save"):
        c=sub.add_parser(cmd)
        if cmd in ("save","check"):
            c.add_argument("record",type=Path)
        if cmd in ("save","backup","protect"):
            c.add_argument("files",nargs="+")
    a=p.parse_args()
    r=a.root.resolve(strict=True)
    if not r.is_dir():
        p.error("course root required")
    if a.op=="inventory":
        result=inventory(r)
    elif a.op=="resume":
        result=resume(r,a.notes)
    elif a.op=="backup":
        result=backup(r,a.notes,a.files)
    elif a.op=="protect":
        result={"protected":digest(r,a.files)}
    else:
        data=json.loads(a.record.read_text(encoding="utf-8-sig"))
        result=save(r,a.notes,data,a.files) if a.op=="save" else {"changed":changes(r,data["protected"])}
    print(json.dumps(result,ensure_ascii=False,indent=2))
    if a.op=="check" and result["changed"]:
        raise SystemExit(1)
