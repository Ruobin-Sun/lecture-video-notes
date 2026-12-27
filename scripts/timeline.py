"""UTF-8 timed captions, clock conversion and verified player offsets. Times in ms internally."""
import argparse, html, json, re, statistics
from decimal import Decimal
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode

CLOCK = r"(?:\d+:)?\d+:\d{2}(?:[.,]\d{1,3})?"
PAIR = re.compile(rf"^({CLOCK})\s*-->\s*({CLOCK})(?:\s.*)?$")
STAMP = re.compile(rf"^\[?({CLOCK})(?:\s*(?:–|-|-->)\s*({CLOCK}))?\]?\s+(.+)$")
TAG = re.compile(r"</?(?:[biuc]|v|lang|ruby|rt)(?:[ .][^>]*)?>|<"+CLOCK+r">", re.I)
SUSPECT = r"\b(?:Graham[ -]+Schmidt|eigen[ -]+(?:v[ae]ctors?|values?)|null[ -]+spice|sign[ -]+theta|Adhemar|[a-z] (?:transposed?|hat|prime))\b"

def ms(t):
    if isinstance(t, bool):
        raise ValueError(t)
    s = str(t).replace(",", ".")
    if ":" in s and not re.fullmatch(CLOCK, s):
        raise ValueError(s)
    parts = s.split(":")
    if not all(re.fullmatch(r"\d+(?:\.\d+)?", x) for x in parts):
        raise ValueError(s)
    value = Decimal(0)
    for i, x in enumerate(parts):
        if i and Decimal(x) >= 60:
            raise ValueError(s)
        value = value * 60 + Decimal(x)
    return int(value * 1000)

def clock(n, precise=False):
    if n < 0:
        raise ValueError("negative time")
    sec, frac = divmod(n, 1000)
    h, rem = divmod(sec, 3600)
    m, s = divmod(rem, 60)
    return (f"{h:02}:" if h else "") + f"{m:02}:{s:02}" + (f".{frac:03}" if precise else "")

def youtube(url):
    u = urlsplit(url)
    if u.scheme != "https":
        return False
    if u.hostname == "youtu.be":
        return bool(u.path.strip("/"))
    return u.hostname in ("youtube.com","www.youtube.com","m.youtube.com","music.youtube.com") and (
        (u.path == "/watch" and bool(dict(parse_qsl(u.query)).get("v"))) or u.path.startswith(("/live/","/shorts/")))

def jump(url, n):
    if not youtube(url) or n < 0:
        raise ValueError("unsupported player or negative time")
    u = urlsplit(url)
    args = [(k,v) for k,v in parse_qsl(u.query) if k not in ("t","start","time_continue")]
    return urlunsplit((u.scheme,u.netloc,u.path,urlencode(args+[("t",f"{n//1000}s")]),""))

def parse(path, terms=()):
    path = Path(path)
    raw = path.read_text(encoding="utf-8-sig")
    rows, issues = [], []
    if path.suffix.lower() == ".json":
        obj = json.loads(raw)
        if isinstance(obj,dict):
            obj = obj.get("cues",obj.get("segments"))
        if not isinstance(obj,list):
            raise ValueError("expected cues or segments")
        for i,x in enumerate(obj,1):
            start = ms(x["start"]) if "start" in x else ms(x["start_ms"]/1000)
            end = ms(x["end"]) if x.get("end") is not None else (
                ms(x["end_ms"]/1000) if "end_ms" in x else start+ms(x["duration"]) if "duration" in x else None)
            rows.append((i,x.get("id",i),start,end,x["text"]))
    elif "-->" in raw and (path.suffix.lower() in (".vtt",".srt") or re.search(r"(?m)^\s*"+CLOCK+r"\s*-->",raw)):
        trimmed=raw.strip()
        line=1+raw[:len(raw)-len(raw.lstrip())].count("\n")
        pos=0
        for b in re.finditer(r"(?ms)^[ \t]*\S.*?(?=\n[ \t]*\n|\Z)",trimmed):
            line+=trimmed.count("\n",pos,b.start())
            pos=b.start()
            lines=b.group().splitlines()
            if re.match(r"^(WEBVTT|NOTE|STYLE|REGION)(\s|$)",lines[0]):
                continue
            i=0 if "-->" in lines[0] else 1

            m=PAIR.fullmatch(lines[i].strip()) if len(lines)>i else None
            if not m or any("-->" in x for x in lines[i+1:]):
                issues.append(f"check block L{line}")
                continue
            rows.append((line,lines[0] if i else None,ms(m[1]),ms(m[2]),"\n".join(lines[i+1:])))
    else:
        for i,line in enumerate(raw.splitlines(),1):
            m=STAMP.match(line.strip())
            if m:
                rows.append([i,None,ms(m[1]),ms(m[2]) if m[2] else None,m[3]])
            elif line.strip() and rows:
                rows[-1][-1]+="\n"+line
            elif line.strip():
                issues.append(f"untimed L{i}")
    result=[]
    for i,(loc,ident,start,end,body) in enumerate(rows,1):
        if end is not None and end<=start:
            raise ValueError(f"invalid range at {loc}")
        clean=" ".join(html.unescape(TAG.sub("",body)).split())
        flags=[]
        if not clean:
            flags.append("empty")
        if re.search(SUSPECT,clean,re.I) or any(t.casefold() in clean.casefold() for t in terms):
            flags.append("check-term")
        ref={"cue":i,"id":ident,"line_or_record":loc,"raw":body,"start_ms":start,"end_ms":end}
        if result:
            prev=result[-1]
            if start<prev["start_ms"]:
                flags.append("out-of-order")
            elif prev["end_ms"] is not None and start<=prev["end_ms"]:
                if clean==prev["text"] and end is not None:
                    prev["refs"].append(ref)
                    prev["end_ms"]=max(prev["end_ms"],end)
                    prev["flags"]=sorted(set(prev["flags"]+["duplicate"]))
                    continue
                if start<prev["end_ms"]:
                    flags.append("overlap")
        result.append(dict(start_ms=start,end_ms=end,text=clean,flags=flags,refs=[ref]))
    return {"source":path.name,"raw_count":len(rows),"issues":issues,"cues":result,
            "status":"timed" if result else "时间戳待核验"}

def mapping(anchors):
    points=[tuple(map(ms,p.split("="))) for p in anchors]
    if len(points)<3 or any(a>=c or b>=d for (a,b),(c,d) in zip(points,points[1:])):
        raise ValueError("supply 3+ ordered matched media=player anchors")
    delta=[b-a for a,b in points]
    if max(delta)-min(delta)>500:
        raise ValueError("drift or cut: split and verify before mapping")
    return int(statistics.median(delta))

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="cmd",required=True)
    c=sub.add_parser("parse")
    c.add_argument("path")
    c.add_argument("--suspect",action="append",default=[])
    c=sub.add_parser("jump")
    c.add_argument("start")
    c.add_argument("--end")
    c.add_argument("--url")
    g=c.add_mutually_exclusive_group()
    g.add_argument("--same-version",action="store_true")
    g.add_argument("--anchor",action="append")
    a=p.parse_args()
    if a.cmd=="parse":
        out=parse(a.path,a.suspect)
    else:
        start=ms(a.start)
        end=ms(a.end) if a.end else None
        if end is not None and end<=start:
            p.error("check end")
        out={"media_ms":[start,end],"media_start":clock(start,True),"player":"时间戳待核验"}
        if a.anchor or a.same_version:
            d=mapping(a.anchor) if a.anchor else 0
            if a.anchor and (start<ms(a.anchor[0].split("=")[0]) or (end or start)>ms(a.anchor[-1].split("=")[0])):
                p.error("outside verified anchors")
            at=start+d
            out.update(offset_ms=d,player_ms=[at,end+d if end is not None else None],
                       player=clock(at)+("–"+clock(end+d) if end is not None else ""))
            if a.url:
                out["link"]=jump(a.url,at)
    print(json.dumps(out,ensure_ascii=False,indent=2))
