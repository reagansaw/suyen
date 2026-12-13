#!/usr/bin/env python3
"""把一支横版原片从 Drive 拉到 suyen/raw/（raw/ 不进 git）。用法：python3 get_raw.py C0006
代号对不上就去 DRIVE.md 的「横版原片」资料夹找，把档案 ID 加进下面的表。"""
import os, subprocess, sys
IDS = {  # RAW → Marketing Video 资料夹里的档案 ID（剧情广告用到的几支）
    "C0004": "1Ec2G0cb3gb7U2-0h20JJ1GFQMYPT7p1g",  # [七位数目标还没达成] → 健康
    "C0006": "1r7c_sPw5XfAuz3vlz-kiupYHt1zUrJIG",  # [翻身变赔钱] → 投资坑
    "C0009": "1Su4G0Hv_52WP-dVHnhqaZ5lxwtTRXECi",  # [贵人还是拖你下水] → 小人
    "C0027": "17l3Vu18gSN6s9R69jDWXDRdP_YNYyUyI",  # [别人求救，你救不救] → 朋友借钱 / 担保
    "C0029": "1NV6UsHoMVh4Pf1U8P2ML-nCqtjK3Xuf2",  # [全家的退路] → 家庭
    "C0048": "1fz9al6yVfdPzOzyPJLSnMMe-9fWnrA1e",  # [报名 CTA] 定稿
}
here = os.path.dirname(os.path.abspath(__file__)); root = here
while not os.path.isdir(os.path.join(root, "remotion", "public", "sfx22")): root = os.path.dirname(root)
raw = os.environ.get("SUYEN_RAW", os.path.join(root, "raw")); os.makedirs(raw, exist_ok=True)
for c in sys.argv[1:]:
    out = os.path.join(raw, c + ".MP4")
    if os.path.exists(out) and os.path.getsize(out) > 5e6: print("已经有:", out); continue
    if c not in IDS: sys.exit(f"{c} 不在表里，先去 DRIVE.md 的资料夹找档案 ID")
    subprocess.run(["curl", "-sL", "--max-time", "900", "-o", out, f"https://drive.usercontent.google.com/download?id={IDS[c]}&export=download&confirm=t"], check=True)
    if os.path.getsize(out) < 5e6: os.remove(out); sys.exit(f"{c} 下载到的不是影片（可能要登录 Drive），请手动下载放进 {raw}")
    print("好了:", out, f"{os.path.getsize(out) / 1e6:.0f}MB")
