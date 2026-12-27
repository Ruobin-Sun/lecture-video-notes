"""Offline structural checks. Does not certify rendering or semantic accuracy."""
import argparse, csv, json, re
from pathlib import Path
from urllib.parse import urlsplit,unquote,parse_qs
from timeline import CLOCK,ms,youtube

def lint(file,root):
    src=file.read_text(encoding="utf-8-sig")
    issues=[]
    body=[]
    fence=None
    last=-1
    for i,line in enumerate(src.splitlines(),1):
        line=re.sub(r"^(?:\s*>\s?)+","",line)
        m=re.match(r"^\s*("+chr(96)+r"{3,}|~{3,})",line)
        if fence:
            if m and m[1][0]==fence[0] and len(m[1])>=len(fence) and not line[m.end():].strip():
                fence=None
            continue
        if m:
            fence=m[1]
            continue
        line=re.sub(chr(96)+r"+.*?"+chr(96)+r"+","",line)
        if re.match(r"^#{1,6}[^#\s]",line):
            issues.append(f"L{i} heading spacing")
        if "{{" in line and re.search(r"\{\{[A-Za-z_]+\}\}",line) and "$" not in line:
            issues.append(f"L{i} template field")
        m=re.match(rf"^##\s+\d+\s*[｜|]\s*\[({CLOCK})(?:[–-]({CLOCK}))?\]",line)
        if m:
            start=ms(m[1])
            end=ms(m[2]) if m[2] else start
            if start<last or (m[2] and end<=start):
                issues.append(f"L{i} timeline order")
            last=end
        body.append(line)
        for label,target in re.findall(r"\[([^\]]*)\]\((<[^>]+>|[^)]+)\)",line):
            target=target.strip("<>")
            u=urlsplit(target)
            if u.scheme:
                if youtube(target) and re.fullmatch(CLOCK+r"(?:[–-]"+CLOCK+r")?",label):
                    sec=ms(re.split("[–-]",label)[0])//1000
                    if parse_qs(u.query).get("t") not in ([str(sec)],[f"{sec}s"]):
                        issues.append(f"L{i} jump mismatch")
                continue
            if u.netloc:
                issues.append(f"L{i} network path unchecked")
                continue
            dest=(file.parent/unquote(u.path)).resolve() if u.path else file
            if not dest.is_relative_to(root) or not dest.is_file():
                issues.append(f"L{i} unresolved local {target}")
            elif u.fragment and dest.suffix.lower()==".md":
                headings=re.findall(r"^#+\s+(.+)$",dest.read_text(encoding="utf-8-sig"),re.M)
                if not any(unquote(u.fragment).lower() in (x.lower(),x.lower().replace(" ","-")) for x in headings):
                    issues.append(f"L{i} check anchor {target}")
        for name in re.findall(r"\[\[([^\]|]+)(?:\|[^\]]*)?\]\]",line):
            name,_,heading=name.partition("#")
            rel=Path(name if Path(name).suffix else name+".md")
            if rel.anchor or ".." in rel.parts or ":" in name:
                issues.append(f"L{i} check vault scope {name}")
                continue
            hits=[file] if not name else [f for f in root.rglob(rel.name) if f.is_file() and
                  f.resolve().is_relative_to(root) and f.as_posix().endswith("/"+rel.as_posix())]
            if len(hits)!=1:
                issues.append(f"L{i} missing or ambiguous wiki {name}")
            elif heading and hits[0].suffix==".md" and heading not in re.findall(r"^#+\s+(.+)$",hits[0].read_text(encoding="utf-8-sig"),re.M):
                issues.append(f"L{i} wiki heading {heading}")
    if fence:
        issues.append("unclosed code fence")
    text="\n".join(body)
    if not re.search(r"^#\s+\S",text,re.M):
        issues.append("missing H1")
    delim=None
    start=0
    for m in re.finditer(r"(?<!\\)\${1,2}",text):
        if not delim:
            delim=m[0]
            start=m.end()
        elif delim!=m[0]:
            issues.append("mixed math delimiters")
        else:
            expr=text[start:m.start()]
            if delim=="$" and "\n" in expr:
                issues.append("multiline inline math")
            stack=[]
            for tok in re.finditer(r"\\(begin|end)\{(\w+\*?)\}|(?<!\\)[{}]",expr):
                if tok[1]=="begin" or tok[0]=="{":
                    stack.append(tok[2] or "{")
                elif not stack or stack.pop()!=(tok[2] or "{"):
                    issues.append("LaTeX nesting")
            if stack:
                issues.append("unclosed LaTeX group/environment")
            for mat in re.finditer(r"\\begin\{([bBpvV]?matrix)\}(.*?)\\end\{\1\}",expr,re.S):
                widths=[len(re.findall(r"(?<!\\)&",x))+1 for x in re.split(r"\\\\",mat[2]) if x.strip()]
                if len(set(widths))!=1:
                    issues.append("matrix columns")
            delim=None
    if delim:
        issues.append("unclosed math")
    return issues

def grade(path):
    with path.open(encoding="utf-8-sig",newline="") as f:
        rows=list(csv.DictReader(f,delimiter="\t"))
    if [r["id"] for r in rows]!=[f"V{i:02}" for i in range(1,21)]:
        raise ValueError("need V01–V20 in order")
    ok=set()
    partial=set()
    invalid=[]
    exempt=set()
    for i,r in enumerate(rows,1):
        s=r["status"]
        if s not in ("PASS","PARTIAL","PENDING","FAIL","NA"):
            invalid.append(r["id"])
        elif s in ("PASS","PARTIAL","NA"):
            if not all(r[k].strip() for k in ("evidence","time","scope")) or (s=="PARTIAL" and not (r["issue"] and r["next"])):
                invalid.append(r["id"])
            elif s=="PASS":
                ok.add(i)
            elif s=="PARTIAL":
                partial.add(i)
            elif i in {2,5,6,9,10,11,12,13,14,15}:
                exempt.add(i)
            else:
                invalid.append(r["id"])
    full=not invalid and len(ok|exempt)==20 and not any(r["issue"].strip() for r in rows)
    seen=ok|partial
    if full:
        level="🟢 完整核验"
    elif 1 in ok and ((3 in seen and 10 in seen) or (4 in seen and 7 in seen and "复听" in rows[6]["scope"])):
        level="🟡 部分核验"
    elif 1 in seen and seen & {5,6,7}:
        level="🟠 文本核验"
    else:
        level="🔴 待核验"
    return {"matrix":path.name,"ceiling":level,"invalid":invalid,
            "pending":[r for i,r in enumerate(rows,1) if i not in ok|exempt or r["issue"].strip()]}

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("files",nargs="+",type=Path)
    p.add_argument("--vault",type=Path)
    a=p.parse_args()
    failed=False
    for f in a.files:
        if f.suffix.lower()==".tsv":
            result=grade(f)
            failed|=bool(result["invalid"])
        else:
            result={"file":str(f),"issues":lint(f.resolve(),(a.vault or f.parent).resolve())}
            failed|=bool(result["issues"])
        print(json.dumps(result,ensure_ascii=False))
    raise SystemExit(int(failed))
