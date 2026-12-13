#!/usr/bin/env python3
"""《小人》直版试看片：① 剧情（剪掉空白 + 字幕）→ 定格「咚」→ ② 老师讲痛点（占位卡）→ ③ CTA（上下 banner）。
只用 ffmpeg，8GB Mac：nice + threads 2。用法：python3 cut_pengyou.py"""
import os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.abspath(os.path.join(here, "..", "..", "..", "..", ".."))
DRAMA = os.path.join(here, "..", "结果", "小人-v1.mp4")
CTA = os.environ.get("SUYEN_INTRO_CTA", "/private/tmp/claude-501/s/587820667472/scratchpad/introcta/intro-cta.mp4")
SFX = os.path.join(root, "remotion/public/sfx22/咚.mp3")
FONT = os.path.join(root, "remotion/public/ivyga/fonts/LantingheiSC-Heavy.ttf")
W = os.environ.get("WORK", "/private/tmp/claude-501/s/587820667472/scratchpad/cut-xr"); os.makedirs(W, exist_ok=True)
OUT = os.path.join(here, "小人-试看-v1.mp4")
ROSE, DEEP, CREAM = (190, 30, 80), (110, 16, 48), (255, 240, 244)
F = lambda s: ImageFont.truetype(FONT, s)

def text_png(path, lines, size, y, fill=(255, 255, 255), stroke=8, canvas=None, hi=None):
    im = canvas or Image.new("RGBA", (1080, 1920), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for k, t in enumerate(lines):
        w = d.textlength(t, font=F(size)); x = (1080 - w) / 2; yy = y + k * int(size * 1.35)
        d.text((x, yy), t, font=F(size), fill=(hi if hi and k == len(lines) - 1 else fill), stroke_width=stroke, stroke_fill=(0, 0, 0))
    im.save(path); return path

# ── ① 剧情：留的段（源秒）和字幕（剪好之后的秒）──
KEEP = [(0.0, 14.2), (16.3, 19.5), (21.6, 25.0)]
# (开始, 结束, 字, y, 字号)：大特写那两句放低、单行，不盖脸
SUBS = [(0.4, 2.9, ["谁把我的报价，卖给对手！"], 1650, 72), (3.4, 4.7, ["老板，不是我！"], 1330, 78), (4.72, 6.5, ["老板，我看到", "她 send 的。"], 1330, 78), (6.9, 8.5, ["跟我八年，", "你卖我？"], 1330, 78),
        (8.52, 9.7, ["现在就走！"], 1330, 78), (10.0, 11.3, ["你会后悔的。"], 1330, 78), (11.8, 13.9, ["老板，", "还好有我。"], 1330, 78),
        (15.18, 17.1, ["Kelvin，下一张", "报价几时给我？"], 1330, 78), (18.46, 20.6, ["你讲，还好有谁？"], 1570, 72)]
DUR1 = sum(b - a for a, b in KEEP); FREEZE = 0.6
subs = [text_png(f"{W}/s{i}.png", l, z, y, hi=(255, 214, 90)) for i, (_, _, l, y, z) in enumerate(SUBS)]
subs.append(text_png(f"{W}/hook.png", ["跟了老板 8 年", "当场被赶走"], 92, 150, hi=(255, 214, 90))); SUBS.append((2.2, 4.7, None, 0, 0))

def run(cmd): subprocess.run(["nice", "-n", "19"] + cmd, check=True)
ENC = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-ar", "48000", "-ac", "2", "-b:a", "160k", "-threads", "2"]

fc = "".join(f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS[v{i}];[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS[a{i}];" for i, (a, b) in enumerate(KEEP))
fc += "".join(f"[v{i}][a{i}]" for i in range(len(KEEP))) + f"concat=n={len(KEEP)}:v=1:a=1[cv][ca];"
fc += f"[cv]fps=30,scale=1080:1920:flags=lanczos,tpad=stop_mode=clone:stop_duration={FREEZE}[b0];"
for i, (s, e, *_r) in enumerate(SUBS):
    fc += f"[b{i}][{i + 2}:v]overlay=0:0:enable='between(t,{s},{e})'[b{i + 1}];"
fc += f"[ca]apad=pad_dur={FREEZE}[cap];[1:a]adelay={int(DUR1 * 1000)}:all=1,volume=1.6[hit];[cap][hit]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[ao]"
ins = ["-i", DRAMA, "-i", SFX]
for p in subs: ins += ["-i", p]
run(["ffmpeg", "-v", "error", "-y"] + ins + ["-filter_complex", fc, "-map", f"[b{len(SUBS)}]", "-map", "[ao]"] + ENC + [f"{W}/p1.mp4"])

# ── ② 老师讲痛点：[贵人还是拖你下水] (C0009) 13.85–23.2，横版放中间不裁，上 banner 题目，下 banner 字幕 ──
RAW = os.environ.get("SUYEN_C0009", "/private/tmp/claude-501/s/587820667472/scratchpad/c0009/C0009.MP4")
T0, T1 = 13.85, 23.2
SUB2 = [(0.05, 2.35, ["那新伙伴", "到底是贵人，"]), (2.4, 4.6, ["还是拖你下水的人？"]), (4.64, 6.35, ["那一次的换错，"]), (6.4, 9.3, ["赔上的可能是", "一整年。"])]
bg2 = Image.new("RGBA", (1080, 1920), DEEP + (255,)); d2 = ImageDraw.Draw(bg2)
for y in range(1920):
    k = 1 - abs(y - 960) / 960; d2.line([(0, y), (1080, y)], fill=tuple(int(DEEP[c] + (ROSE[c] - DEEP[c]) * k * 0.55) for c in range(3)) + (255,))
text_png(f"{W}/bg2.png", ["身边的人，"], 76, 44, fill=CREAM, stroke=0, canvas=bg2)
text_png(f"{W}/bg2.png", ["贵人还是小人？"], 112, 140, fill=(255, 214, 90), stroke=0, canvas=Image.open(f"{W}/bg2.png"))
sub2 = [text_png(f"{W}/t{i}.png", l, 80, 1456, fill=CREAM, stroke=0, hi=(255, 214, 90)) for i, (_, _, l) in enumerate(SUB2)]
# 放大：从横版裁 853x900（对着她），放成 1080x1140，窗口 y=290–1430
fc2 = "[0:v]fps=30,crop=947:1000:527:40,scale=1080:1140:flags=lanczos[v];[1:v][v]overlay=0:290:shortest=1[c0];"
for i, (s_, e_, _) in enumerate(SUB2):
    fc2 += f"[c{i}][{i + 2}:v]overlay=0:0:enable='between(t,{s_},{e_})'[c{i + 1}];"
fc2 += "[0:a]loudnorm=I=-14:TP=-1.5:LRA=11[a]"
ins2 = ["-ss", str(T0), "-t", str(T1 - T0), "-i", RAW, "-loop", "1", "-i", f"{W}/bg2.png"]
for p in sub2: ins2 += ["-i", p]
run(["ffmpeg", "-v", "error", "-y"] + ins2 + ["-filter_complex", fc2, "-map", f"[c{len(SUB2)}]", "-map", "[a]", "-t", str(T1 - T0)] + ENC + [f"{W}/p2.mp4"])

# ── ③ CTA：原片 [报名 CTA] (C0048) 3.85–31.2（没有烧字幕），裁到她身上放大，上 banner 大会名，下 banner 字幕 + 日期 ──
RAW3 = os.environ.get("SUYEN_C0048", "/private/tmp/claude-501/s/587820667472/scratchpad/c0048/C0048.MP4")
# 定稿剪法（原片目录.md）：4.30–7.40 / 7.70–11.85 / 13.57–23.10 / 27.10–，最后一段收在 31.9（后面是没声音的笑）
KEEP3 = [(4.30, 7.40), (7.70, 11.85), (13.57, 23.10), (27.10, 31.90)]
SUB3 = [(0.0, 1.75, ["我为大家准备了"]), (1.8, 4.05, ["三天完全免费的"]), (4.1, 7.25, ["2027 年", "奇门战略大会"]), (7.28, 8.88, ["你在 2027 年"]), (8.92, 12.18, ["那么混乱的", "赤马红羊年"]),
        (12.24, 14.53, ["依然抓准趋势"]), (14.58, 16.78, ["落实你想要的结果"]), (16.94, 19.13, ["那么马上报名"]), (19.16, 21.58, ["我们到时见"])]
bg = Image.new("RGBA", (1080, 1920), DEEP + (255,)); d = ImageDraw.Draw(bg)
for y in range(1920):
    k = 1 - abs(y - 960) / 960; d.line([(0, y), (1080, y)], fill=tuple(int(DEEP[c] + (ROSE[c] - DEEP[c]) * k * 0.55) for c in range(3)) + (255,))
text_png(f"{W}/bg.png", ["3 天 · 完全免费"], 76, 44, fill=CREAM, stroke=0, canvas=bg)
text_png(f"{W}/bg.png", ["2027 奇门战略大会"], 108, 144, fill=(255, 214, 90), stroke=0, canvas=Image.open(f"{W}/bg.png"))
text_png(f"{W}/bg.png", ["1月8–10日 · Zoom 线上 · 点下面报名"], 50, 1694, fill=(255, 214, 90), stroke=0, canvas=Image.open(f"{W}/bg.png"))
text_png(f"{W}/bg.png", ["传统文化学习与分享，不保证任何结果。剧情纯属虚构。"], 28, 1790, fill=(240, 200, 210), stroke=0, canvas=Image.open(f"{W}/bg.png"))
sub3 = [text_png(f"{W}/u{i}.png", l, 80, 1456, fill=CREAM, stroke=0) for i, (_, _, l) in enumerate(SUB3)]
fc3 = "".join(f"[0:v]trim={x}:{y},setpts=PTS-STARTPTS[k{i}];[0:a]atrim={x}:{y},asetpts=PTS-STARTPTS[q{i}];" for i, (x, y) in enumerate(KEEP3))
fc3 += "".join(f"[k{i}][q{i}]" for i in range(len(KEEP3))) + f"concat=n={len(KEEP3)}:v=1:a=1[kv][ka];"
fc3 += "[kv]fps=30,crop=947:1000:527:60,scale=1080:1140:flags=lanczos[v];[1:v][v]overlay=0:290:shortest=1[e0];"
for i, (s_, e_, _) in enumerate(SUB3):
    fc3 += f"[e{i}][{i + 2}:v]overlay=0:0:enable='between(t,{s_},{e_})'[e{i + 1}];"
fc3 += "[ka]loudnorm=I=-14:TP=-1.5:LRA=11[a]"
ins3 = ["-i", RAW3, "-loop", "1", "-i", f"{W}/bg.png"]
for p in sub3: ins3 += ["-i", p]
run(["ffmpeg", "-v", "error", "-y"] + ins3 + ["-filter_complex", fc3, "-map", f"[e{len(SUB3)}]", "-map", "[a]", "-t", str(sum(y - x for x, y in KEEP3))] + ENC + [f"{W}/p3.mp4"])

open(f"{W}/list.txt", "w").write("".join(f"file '{W}/p{i}.mp4'\n" for i in (1, 2, 3)))
run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{W}/list.txt", "-c", "copy", "-movflags", "+faststart", OUT])
print("好了:", OUT)
