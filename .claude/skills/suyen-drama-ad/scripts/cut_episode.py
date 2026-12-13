#!/usr/bin/env python3
"""Suyen 剧情广告：把一集剪成直版 1080x1920 —— ① 戏剧开头 → 定格「咚」→ ② content（老师讲痛点）→ ③ CTA。
用法：python3 cut_episode.py <这一集的.json>      例子在 examples/
只用 ffmpeg + PIL。8GB Mac：外面套 heavy-run.sh，这里已经 nice + threads 2。
原片放 suyen/raw/（或 $SUYEN_RAW），没有就先跑 get_raw.py。成片写在 json 旁边。"""
import json, os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont

cfg_path = os.path.abspath(sys.argv[1]); cfg = json.load(open(cfg_path)); cdir = os.path.dirname(cfg_path)
root = os.path.dirname(os.path.abspath(__file__))
while not os.path.isdir(os.path.join(root, "remotion", "public", "sfx22")): root = os.path.dirname(root)
RAW = os.environ.get("SUYEN_RAW", os.path.join(root, "raw"))
SFX = os.path.join(root, "remotion/public/sfx22/咚.mp3")
FONT = os.path.join(root, "remotion/public/ivyga/fonts/LantingheiSC-Heavy.ttf")
if not os.path.exists(FONT): FONT = "/System/Library/Fonts/Hiragino Sans GB.ttc"
W = tempfile.mkdtemp(prefix="suyen-drama-")
ROSE, DEEP, CREAM, GOLD, PINK = (190, 30, 80), (110, 16, 48), (255, 240, 244), (255, 214, 90), (240, 200, 210)
WIN_Y, WIN_H = 290, 1140          # 老师那一格：y=290–1430，上面 banner 放题目，下面 banner 放字幕
SUB_Y, SUB_LOW = 1330, 1600       # 剧情字幕平常的位置；大特写（脸占满画面）时放低到衣领
ENC = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-ar", "48000", "-ac", "2", "-b:a", "160k", "-threads", "2"]
LOUD = "loudnorm=I=-14:TP=-1.5:LRA=11"
F = lambda s: ImageFont.truetype(FONT, s)
def run(cmd): subprocess.run(["nice", "-n", "19", "ffmpeg", "-v", "error", "-y"] + cmd, check=True)
def raw(name):
    p = name if os.path.isabs(name) else os.path.join(RAW, name + ".MP4") if not name.lower().endswith((".mp4", ".mov")) else os.path.join(cdir, name)
    if not os.path.exists(p): sys.exit(f"找不到 {p} —— 原片先跑 get_raw.py，剧情片先从 studio 下载")
    return p

def text(im, lines, size, y, fill=CREAM, stroke=0, hi=None):
    """在 im 上居中写几行字；hi = 最后一行的颜色"""
    d = ImageDraw.Draw(im)
    for k, t in enumerate(lines):
        x = (1080 - d.textlength(t, font=F(size))) / 2
        d.text((x, y + k * int(size * 1.35)), t, font=F(size), fill=(hi if hi and k == len(lines) - 1 else fill), stroke_width=stroke, stroke_fill=(0, 0, 0))
    return im
def clear(): return Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
def banner(small, big, extra=()):
    """玫红底：上面一行小字 + 一行黄色大字；extra = [(字, 字号, y, 颜色)]"""
    im = Image.new("RGBA", (1080, 1920), DEEP + (255,)); d = ImageDraw.Draw(im)
    for y in range(1920):
        k = 1 - abs(y - 960) / 960; d.line([(0, y), (1080, y)], fill=tuple(int(DEEP[c] + (ROSE[c] - DEEP[c]) * k * 0.55) for c in range(3)) + (255,))
    text(im, [small], 76, 44); big_size = 124
    while ImageDraw.Draw(im).textlength(big, font=F(big_size)) > 1000: big_size -= 4
    text(im, [big], big_size, 140, fill=GOLD)
    for t, z, y, col in extra: text(im, [t], z, y, fill=col)
    return im
def overlays(label, n, subs, first_input):
    """接一串「某一段时间才出现」的字幕图层，回传 (filter 字串, 最后的 label)"""
    s = ""
    for i, sub in enumerate(subs):
        s += f"[{label}{i}][{first_input + i}:v]overlay=0:0:enable='between(t,{sub[0]},{sub[1]})'[{label}{i + 1}];"
    return s, f"[{label}{len(subs)}]"
def cuts(keep, vin="0:v", ain="0:a", tag="k"):
    s = "".join(f"[{vin}]trim={a}:{b},setpts=PTS-STARTPTS[{tag}v{i}];[{ain}]atrim={a}:{b},asetpts=PTS-STARTPTS[{tag}a{i}];" for i, (a, b) in enumerate(keep))
    return s + "".join(f"[{tag}v{i}][{tag}a{i}]" for i in range(len(keep))) + f"concat=n={len(keep)}:v=1:a=1[{tag}V][{tag}A];"

# ── ① 戏剧开头：剪掉没人讲话的空白 + 字幕 + 画面大字（钩子）+ 定格「咚」──
D = cfg["drama"]; keep = D["keep"]; dur1 = sum(b - a for a, b in keep); freeze = D.get("freeze", 0.6)
subs = []
for i, sub in enumerate(D["subs"]):                      # [开始, 结束, [行...], "low"(可省)]
    low = len(sub) > 3 and sub[3] == "low"
    text(clear(), sub[2], 72 if low else 78, SUB_LOW if low else SUB_Y, fill=(255, 255, 255), stroke=8, hi=GOLD).save(f"{W}/s{i}.png"); subs.append((sub[0], sub[1], f"{W}/s{i}.png"))
if D.get("hook_text"):                                   # {"lines": [...], "from": 秒, "to": 秒}：镜头拉开后才出现，放最上面，不盖脸
    h = D["hook_text"]; text(clear(), h["lines"], h.get("size", 84), h.get("y", 120), fill=(255, 255, 255), stroke=8, hi=GOLD).save(f"{W}/hook.png"); subs.append((h["from"], h["to"], f"{W}/hook.png"))
fc = cuts(keep) + f"[kV]fps=30,scale=1080:1920:flags=lanczos,tpad=stop_mode=clone:stop_duration={freeze}[b0];"
o, last = overlays("b", 0, subs, 2); fc += o
fc += f"[kA]apad=pad_dur={freeze}[cap];[1:a]adelay={int(dur1 * 1000)}:all=1,volume=1.6[hit];[cap][hit]amix=inputs=2:duration=first:normalize=0,{LOUD}[ao]"
ins = ["-i", raw(D["file"]), "-i", SFX]
for s in subs: ins += ["-i", s[2]]
run(ins + ["-filter_complex", fc, "-map", last, "-map", "[ao]"] + ENC + [f"{W}/p1.mp4"])

# ── ② ③ 老师的两段：横版原片裁到她身上放大，放中间；上 banner 题目，下 banner 字幕 ──
def teacher(part, C, out, extra=()):
    keep = C["keep"]; crop = C.get("crop", [947, 1000, 527, 60])   # 裁框 [宽, 高, x, y]，宽:高 要是 1080:1140
    banner(C["title"][0], C["title"][1], extra).save(f"{W}/{part}bg.png")
    pngs = []
    for i, sub in enumerate(C["subs"]):
        text(clear(), sub[2], 80, 1456, hi=GOLD if C.get("hi", True) else None).save(f"{W}/{part}{i}.png"); pngs.append(f"{W}/{part}{i}.png")
    fc = cuts(keep) + f"[kV]fps=30,crop={crop[0]}:{crop[1]}:{crop[2]}:{crop[3]},scale=1080:{WIN_H}:flags=lanczos[v];[1:v][v]overlay=0:{WIN_Y}:shortest=1[{part}0];"
    o, last = overlays(part, 0, C["subs"], 2); fc += o + f"[kA]{LOUD}[a]"
    ins = ["-i", raw(C["file"]), "-loop", "1", "-i", f"{W}/{part}bg.png"]
    for p in pngs: ins += ["-i", p]
    run(ins + ["-filter_complex", fc, "-map", last, "-map", "[a]", "-t", str(sum(b - a for a, b in keep))] + ENC + [out])

teacher("c", cfg["content"], f"{W}/p2.mp4")

CTA = {  # 默认 CTA：[报名 CTA] (C0048) 的定稿剪法（原片目录.md），21.6 秒
    "file": "C0048", "crop": [947, 1000, 527, 60], "hi": False, "title": ["3 天 · 完全免费", "2027 奇门战略大会"],
    "keep": [[4.30, 7.40], [7.70, 11.85], [13.57, 23.10], [27.10, 31.90]],
    "subs": [[0.0, 1.75, ["我为大家准备了"]], [1.8, 4.05, ["三天完全免费的"]], [4.1, 7.25, ["2027 年", "奇门战略大会"]], [7.28, 8.88, ["你在 2027 年"]], [8.92, 12.18, ["那么混乱的", "赤马红羊年"]],
             [12.24, 14.53, ["依然抓准趋势"]], [14.58, 16.78, ["落实你想要的结果"]], [16.94, 19.13, ["那么马上报名"]], [19.16, 21.58, ["我们到时见"]]],
}
CTA.update(cfg.get("cta", {}))
teacher("e", CTA, f"{W}/p3.mp4", extra=[("1月8–10日 · Zoom 线上 · 点下面报名", 50, 1694, GOLD), ("传统文化学习与分享，不保证任何结果。剧情纯属虚构。", 28, 1790, PINK)])

out = os.path.join(cdir, cfg["out"])
open(f"{W}/list.txt", "w").write("".join(f"file '{W}/p{i}.mp4'\n" for i in (1, 2, 3)))
run(["-f", "concat", "-safe", "0", "-i", f"{W}/list.txt", "-c", "copy", "-movflags", "+faststart", out])
print("好了:", out)
