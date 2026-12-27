"""Inspect a local recording, find candidate cuts, or sample an evidence-backed interval."""
import argparse, json, os, re, shutil, subprocess, tempfile
from pathlib import Path
from timeline import ms

def execute(cmd):
    r=subprocess.run(cmd,stdin=subprocess.DEVNULL,capture_output=True,text=True,encoding="utf-8",errors="replace")
    if r.returncode:
        raise RuntimeError(r.stderr[-700:])
    return r

def ffmpeg():
    cmd=os.getenv("LVN_FFMPEG") or shutil.which("ffmpeg")
    if not cmd:
        try:
            import imageio_ffmpeg
            cmd=imageio_ffmpeg.get_ffmpeg_exe()
        except (ImportError,RuntimeError):
            raise RuntimeError("FFmpeg unavailable; use accessible player or text only") from None
    return [cmd,"-hide_banner","-nostdin","-n","-protocol_whitelist","file,pipe"]

def probe(path):
    probe=shutil.which("ffprobe")
    if probe:
        return json.loads(execute([probe,"-v","error","-protocol_whitelist","file,pipe","-show_entries",
            "format=duration:stream=index,codec_type,codec_name,width,height,avg_frame_rate,sample_rate",
            "-of","json",path]).stdout)
    s=execute(ffmpeg()+["-i",path,"-t","0.2","-f","null","-"]).stderr.split("Stream mapping:")[0]
    fields={}
    for key,pattern in [("duration",r"Duration: ([0-9:.]+)"),("size",r"Video: .+?\b([1-9]\d*x[1-9]\d*)\b"),
                        ("fps",r"(\d+(?:\.\d+)?) fps"),("audio",r"Audio: ([^\n]+)")]:
        m=re.search(pattern,s)
        fields[key]=m[1] if m else None
    return fields

def interval(path,start,end,mode,directory=None):
    lo,hi=ms(start),ms(end)
    if not 0<=lo<hi:
        raise ValueError("invalid event bounds")
    if mode=="cuts":
        r=execute(ffmpeg()+["-ss",str(lo/1000),"-i",path,"-t",str((hi-lo)/1000),
            "-an","-vf",r"scale=320:-2,select=gt(scene\,0.28),showinfo","-fps_mode","vfr","-f","null","-"])
        return {"candidate_seconds":[round(lo/1000+float(x),3) for x in re.findall(r"pts_time:\s*([\d.]+)",r.stderr)
                                     if float(x)<(hi-lo)/1000]}
    if not directory:
        raise ValueError("supply --out under authorized assets")
    dst=Path(directory)
    dst.mkdir(parents=True,exist_ok=True)
    run=Path(tempfile.mkdtemp(prefix=f"event-{lo}-",dir=dst))
    if mode=="audio":
        f=run/"replay.wav"
        execute(ffmpeg()+["-ss",str(lo/1000),"-i",path,"-t",str((hi-lo)/1000),"-vn","-ac","1","-ar","16000",f])
        if f.stat().st_size<100:
            raise ValueError("empty audio")
        return {"file":str(f),"requested_ms":[lo,hi]}
    items=[]
    for label,t in (("before",max(0,lo-1200)),("during",(lo+hi)//2),
                    ("finish",max(lo,hi-250)),("after",hi+700)):
        f=run/f"{label}-{t}.jpg"
        execute(ffmpeg()+["-ss",str(t/1000),"-i",path,"-frames:v","1","-q:v","2",f])
        items.append({"requested_ms":t,"file":str(f) if f.exists() and f.stat().st_size else None})
    return {"samples":items,"reviewed":False}

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode",choices=["probe","frames","audio","cuts"])
    p.add_argument("file",type=Path)
    p.add_argument("--start")
    p.add_argument("--end")
    p.add_argument("--out")
    a=p.parse_args()
    f=a.file.resolve(strict=True)
    if not f.is_file() or f.suffix.lower() not in (".mp4",".mkv",".webm",".mov",".m4a",".wav",".mp3",".avi",".ogg"):
        p.error("local media file required")
    if a.mode!="probe" and not (a.start and a.end):
        p.error("specify --start and --end")
    try:
        print(json.dumps(probe(f) if a.mode=="probe" else interval(f,a.start,a.end,a.mode,a.out),ensure_ascii=False))
    except (RuntimeError,OSError,ValueError) as e:
        p.error(str(e))
