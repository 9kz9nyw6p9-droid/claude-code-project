#!/usr/bin/env python3
"""Vertical event-report builder. See README.md.

  build.py PROJECT            final 1080x1920 video
  build.py PROJECT --draft    fast low-resolution preview, no stabilisation
  build.py PROJECT --check    validate report.json only
  build.py PROJECT --sheets   contact sheet per raw clip, to choose shots from
  build.py PROJECT --pauses   pauses in the narration, to choose voice parts from
"""
import argparse, hashlib, json, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
FPS = 30
GRADE = ("unsharp=5:5:0.5,eq=contrast=1.06:saturation=0.93:gamma=1.03,"
         "colorbalance=rm=-0.03:bm=0.04")


def ff(*args):
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *map(str, args)], check=True)


def probe(path, entries):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", entries, "-of", "json", str(path)],
                       check=True, capture_output=True, text=True)
    return json.loads(r.stdout)


def length(path):
    return float(probe(path, "format=duration")["format"]["duration"])


def check(p, c):
    """Return (errors, warnings) in Arabic."""
    err, warn, lens = [], [], {}

    def clip(rel, start, dur, what):
        f = p / rel
        if not f.is_file():
            err.append(f"{what}: الملف غير موجود: {rel}")
            return
        lens.setdefault(rel, length(f))
        if start < 0 or dur <= 0 or start + dur > lens[rel] + 0.05:
            err.append(f"{what}: المدى {start}–{start + dur:.2f} خارج {rel} (طوله {lens[rel]:.2f} ث)")

    for i, s in enumerate(c["shots"], 1):
        clip(s["file"], s["start"], s["dur"], f"لقطة {i}")
    T, end = c["duration"], c["end"]["at"]
    total = sum(s["dur"] for s in c["shots"])
    if total < end + 0.5:
        err.append(f"اللقطات تغطي {total:.2f} ث فقط، وشاشة الختام تكتمل عند {end + 0.5:.2f}")
    if end + 2 > T:
        warn.append("شاشة الختام أقصر من ثانيتين")
    last, name = 0, "البداية"
    for i, v in enumerate(c["voice"]["parts"], 1):
        clip(c["voice"]["file"], v["from"], v["to"] - v["from"], f"تعليق {i}")
        if v["at"] < last - 0.01:
            err.append(f"تعليق {i} يبدأ عند {v['at']} ويتداخل مع {name} (ينتهي {last:.2f})")
        last, name = v["at"] + v["to"] - v["from"], f"تعليق {i}"
    if last > T:
        err.append(f"التعليق ينتهي عند {last:.2f} بعد نهاية الفيديو {T}")
    for i, n in enumerate(c.get("natural", []), 1):
        clip(n["file"], n["start"], n["dur"], f"صوت طبيعي {i}")
        if n.get("speech"):
            for j, v in enumerate(c["voice"]["parts"], 1):
                if v["at"] < n["at"] + n["dur"] - 0.6 and v["at"] + v["to"] - v["from"] > n["at"] + 0.3:
                    err.append(f"صوت طبيعي {i} يتداخل مع تعليق {j}")
    if c.get("music"):
        clip(c["music"]["file"], c["music"].get("start", 0), T, "الموسيقى")
    prev = 0
    for i, t in enumerate(c.get("titles", []), 1):
        if t["until"] - t["at"] < 0.8 or t["at"] < prev:
            err.append(f"عنوان {i}: توقيته قصير أو متداخل مع اللي قبله")
        prev = t["until"]
    for rel in {s["file"] for s in c["shots"]}:
        if (p / rel).is_file():
            v = probe(p / rel, "stream=codec_type,color_transfer")["streams"]
            if any(x.get("color_transfer") in ("arib-std-b67", "smpte2084") for x in v):
                warn.append(f"{rel} مصوّر HDR وقد تطلع ألوانه باهتة")
    return err, warn


def shot(p, work, s, draft):
    key = hashlib.sha1(json.dumps([s, draft, GRADE, (p / s["file"]).stat().st_size]).encode()).hexdigest()[:12]
    out = work / f"shot_{key}.mp4"
    if out.exists():
        return out
    w, h = (540, 960) if draft else (1080, 1920)
    fit = f"scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h}"
    src = ["-threads", 2, "-ss", s["start"], "-t", s["dur"] + 0.3, "-i", p / s["file"], "-an"]
    stab = ""
    if not draft and s.get("stabilize", True):
        trf = work / f"{key}.trf"
        ff(*src, "-vf", f"{fit},vidstabdetect=shakiness=6:accuracy=9:result='{trf}'", "-f", "null", "-")
        stab = f"vidstabtransform=input='{trf}':smoothing=20:maxshift=40:maxangle=0.01:zoom=9:optzoom=0,"
    tmp = work / f"tmp_{key}.mp4"
    ff(*src, "-vf", f"{fit},{stab}{GRADE},fps={FPS},setsar=1,tpad=stop_mode=clone:stop_duration=1,format=yuv420p",
       "-frames:v", round(s["dur"] * FPS), "-c:v", "libx264", "-preset", "ultrafast" if draft else "veryfast",
       "-crf", 23 if draft else 14, tmp)
    tmp.rename(out)
    return out


def audio(p, work, c):
    T, V, N, M = c["duration"], c["voice"]["parts"], c.get("natural", []), c.get("music")
    inp, g, mix = ["-i", p / c["voice"]["file"]], "", "[v]"
    g += f"[0]asplit={len(V)}" + "".join(f"[i{i}]" for i in range(len(V))) + ";"
    for i, v in enumerate(V):
        d = v["to"] - v["from"]
        g += (f"[i{i}]atrim={v['from']}:{v['to']},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,"
              f"afade=t=out:st={d - .03:.3f}:d=0.03,adelay={round(v['at'] * 1000)}:all=1[p{i}];")
    g += "".join(f"[p{i}]" for i in range(len(V)))
    g += (f"amix={len(V)}:normalize=0:duration=longest,aresample=48000,aformat=channel_layouts=mono,"
          f"highpass=f=75,equalizer=f=3500:t=q:w=1:g=2,loudnorm=I=-16:TP=-2,aresample=48000,"
          f"apad=whole_dur={T},asplit[vo][sc];[vo]pan=stereo|c0=c0|c1=c0[v];")
    n = 1
    if M:
        inp += ["-i", p / M["file"]]
        vol = str(M.get("volume", 0.36))
        for x in N:                                   # dip the music under speech from the event
            if x.get("speech"):
                a, b = x["at"] - 0.3, x["at"] + x["dur"] + 0.1
                vol += f"*(1-0.85*max(0,min(clip((t-{a:.2f})/0.5,0,1),clip(({b:.2f}-t)/0.6,0,1))))"
        g += (f"[1]atrim=start={M.get('start', 0)}:duration={T},asetpts=PTS-STARTPTS,aresample=48000,"
              f"aformat=channel_layouts=stereo,volume='{vol}':eval=frame,afade=t=in:d=0.4,"
              f"afade=t=out:st={T - 1.5}:d=1.5[m0];"
              "[m0][sc]sidechaincompress=threshold=0.03:ratio=3:attack=80:release=600[m];")
        mix += "[m]"
        n = 2
    else:
        g += "[sc]anullsink;"
    for i, x in enumerate(N):
        inp += ["-ss", x["start"], "-t", x["dur"], "-i", p / x["file"]]
        level = ("highpass=f=100,afftdn=nr=8,loudnorm=I=-17:TP=-2,aresample=48000" if x.get("speech")
                 else f"volume={x.get('volume', 1.6)}")
        g += (f"[{n}]aresample=48000,aformat=channel_layouts=stereo,{level},afade=t=in:d=0.3,"
              f"afade=t=out:st={x['dur'] - .6:.3f}:d=0.6,adelay={round(x['at'] * 1000)}:all=1[n{i}];")
        mix += f"[n{i}]"
        n += 1
    g += f"{mix}amix={mix.count('[')}:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000,atrim=0:{T}[a]"
    out = work / "mix.wav"
    ff(*inp, "-filter_complex", g, "-map", "[a]", out)
    return out


def assemble(p, work, c, shots, mix, draft):
    T = c["duration"]
    w, h = (540, 960) if draft else (1080, 1920)
    lst = work / "shots.txt"
    lst.write_text("".join(f"file '{s.name}'\n" for s in shots))
    inp = ["-f", "concat", "-i", lst, "-loop", 1, "-framerate", FPS, "-t", T, "-i", work / "end.png"]
    g, last, n = f"[0]tpad=stop_mode=clone:stop_duration={T},trim=0:{T},fade=t=in:d=0.4[k];", "k", 2
    for i, t in enumerate(c.get("titles", [])):
        d = round(t["until"] - t["at"], 3)
        for img in ("grad.png", f"t{i}.png"):
            inp += ["-loop", 1, "-framerate", FPS, "-t", d, "-i", work / img]
            g += (f"[{n}]scale={w}:{h},format=rgba,fade=t=in:d=0.35:alpha=1,fade=t=out:st={d - .35:.3f}:d=0.35:alpha=1,"
                  f"setpts=PTS+{t['at']}/TB[c{n}];[{last}][c{n}]overlay=eof_action=pass[k{n}];")
            last, n = f"k{n}", n + 1
    g += (f"[1]scale={w}:{h},format=rgba,fade=t=in:st={c['end']['at']}:d=0.5:alpha=1[e];"
          f"[{last}][e]overlay,fade=t=out:st={T - .6}:d=0.6,format=yuv420p[v]")
    out = p / "output" / (c["name"] + ("_draft" if draft else "") + ".mp4")
    out.parent.mkdir(exist_ok=True)
    ff(*inp, "-i", mix, "-filter_complex", g, "-map", "[v]", "-map", f"{n}:a", "-t", T, "-r", FPS,
       "-c:v", "libx264", "-preset", "ultrafast" if draft else "veryfast", "-crf", 26 if draft else 19,
       "-maxrate", "14M", "-bufsize", "20M", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
       "-map_metadata", -1, "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out)
    return out


def sheets(p):
    out = p / "work" / "sheets"
    out.mkdir(parents=True, exist_ok=True)
    clips = sorted(f for f in (p / "raw").iterdir() if f.suffix.lower() in (".mov", ".mp4", ".m4v"))

    def one(f):
        d = length(f)
        ff("-threads", 2, "-i", f, "-vf", f"fps=20/{d},scale=200:-2,tile=10x2", "-frames:v", 1, out / (f.stem + ".jpg"))
        return f"{f.name}  {d:.1f} ث  (صورة كل {d / 20:.2f} ث)"
    with ThreadPoolExecutor(3) as ex:
        print(*ex.map(one, clips), sep="\n")
    print("→", out)


def pauses(p, c):
    f = p / c["voice"]["file"]
    r = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", str(f), "-af", "silencedetect=n=-38dB:d=0.18", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    for a, b in zip(re.findall(r"silence_start: ([\d.]+)", r), re.findall(r"silence_end: ([\d.]+)", r)):
        print(f"{float(a):6.2f} – {float(b):6.2f}   قص عند {(float(a) + float(b)) / 2:.2f}")
    print(f"الطول {length(f):.2f}")


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("project", type=Path)
    a.add_argument("--config", default="report.json", help="settings file inside PROJECT")
    for o in ("draft", "check", "sheets", "pauses"):
        a.add_argument("--" + o, action="store_true")
    o = a.parse_args()
    p = o.project.resolve()
    if o.sheets:
        return sheets(p)
    c = json.loads((p / o.config).read_text("utf8"))
    if o.pauses:
        return pauses(p, c)
    err, warn = check(p, c)
    for x in warn:
        print("تنبيه:", x)
    if err:
        sys.exit("\n".join("خطأ: " + x for x in err))
    print("الإعدادات سليمة")
    if o.check:
        return
    work = p / "work"
    work.mkdir(exist_ok=True)
    subprocess.run(["node", str(HERE / "titles.js"), str(p / o.config), str(work)], check=True)
    with ThreadPoolExecutor(4) as ex:
        shots = list(ex.map(lambda s: shot(p, work, s, o.draft), c["shots"]))
    print("→", assemble(p, work, c, shots, audio(p, work, c), o.draft))


if __name__ == "__main__":
    main()
