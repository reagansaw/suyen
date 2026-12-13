#!/usr/bin/env python3
"""Suyen 2027 大会 · 前段剧 7 支。照 AHBB 剧情第二批的做法：
角色卡 GPT Image 2（16:9 三格）→ 影片 HappyWan 480p fast、9:16、一镜到底 + 急推。只搭不按 Run。
用法：python3 build_canvas.py [--check]    （不加 --check 就更新同一张画布）"""
import json, os, re, sys, time, urllib.request, urllib.error
here = os.path.dirname(os.path.abspath(__file__))
WID = "d67c561a-9271-4f5d-b9ed-359509bfca08"
API = "https://lqcgpujpfdnrxtpuvyfq.supabase.co/functions/v1/aigoal-api"

def key():
    k = os.environ.get("AIGOAL_STUDIO_KEY")
    if k: return k
    env = os.path.abspath(os.path.join(here, "..", "..", "..", "..", ".env"))
    return [l.split("=", 1)[1].strip() for l in open(env) if l.startswith("AIGOAL_STUDIO_KEY=")][0]
def call(a, **kw):
    req = urllib.request.Request(API, data=json.dumps({"action": a, **kw}).encode(), headers={"authorization": f"Bearer {key()}", "content-type": "application/json"})
    try: return json.loads(urllib.request.urlopen(req, timeout=300).read())
    except urllib.error.HTTPError as e: sys.exit(f"{a} 失败 {e.code}: {e.read().decode()[:1500]}")

# ── 角色卡和外形一句话：从 角色卡.md 读 ──
md = open(os.path.join(here, "角色卡.md")).read()
CARDP = dict(re.findall(r"^- \*\*图(\w)\*\*：「(.+)」$", md, re.M))
LOOK = {k: (n, d) for k, n, d in re.findall(r"^- 图(\w) (.+?)（《.+?》）：(.+)$", md, re.M)}

def rows(path):
    out = []
    for l in open(os.path.join(here, path)):
        m = re.match(r"^\| (\d+)–(\d+) \| (.+?) \| (.*?) \|$", l.strip())
        if m: out.append((int(m[1]), int(m[2]), m[3], m[4]))
    return out

TOP = "No subtitles. No on-screen text.\n"
CARD = "@image1 等角色设定图三格都是同一个人，只参考脸、发型、身材和衣服，不要画出格子、分隔线和灰底。\n"
STYLE = "风格：现在红的 AI 短剧那种情绪张力，真人实拍质感，{emo}。每一秒都有人在讲话，一句顶一句，没有冷场。细腻 35mm 胶片颗粒，皮肤看得到毛孔，不磨皮、不美颜、没有塑料感或 CG 感。\n"
ZH = "台词讲马来西亚口语华语（马来西亚华人口音，不是中国大陆或台湾口音），每句都只讲一次，口型同步。\n"
NEG = ("不要：剪接、跳切、慢动作、字幕、画面上任何字和数字、手机屏幕或纸上出现任何可读的字、品牌标志、水印、多余手指、变脸、换衣服、穿模、人物换位、背景音乐。\n"
       "No subtitles, no on-screen text, no watermark, no logos. No morphing faces, no extra fingers. No background music.")

FILMS = [
 dict(id="xi", name="喜《开张大吉》", file="喜-开张大吉/剧本-v3.md", imgs="AB", zoom=17,
  one="朋友的新厂开张，老板当众感谢他，原来三年前这盘生意第一个找的是他，他讲考虑一下",
  emo="国辉越讲越开心，阿明的笑一点一点僵掉，反差越大越好",
  extra="宾客：十几个马来西亚华人男女，穿得整齐，站在后面拍手。两只舞狮（一红一金）在背景。",
  pos="国辉站在画面左边，阿明站在右边，两个人并肩、都面向镜头这一侧；宾客和舞狮在他们后面。",
  scene="巴生工业区一间新工厂的大门口，白天，门口两排花篮、红布、满地红色炮仗纸，后面停着一排白色罗里，厂的招牌是看不清字的大牌子。",
  light="白天的大太阳从侧上方照下来（光源）；红布和花篮把脸映得有点暖红（光行为）；暖红、金色，喜气（色调）。",
  sound="远处舞狮的锣鼓声、宾客的笑声和拍手声"),
 dict(id="nu", name="怒《团圆饭》", file="怒-团圆饭/剧本-v3.md", imgs="CDE", zoom=18,
  one="年尾团圆饭上大哥要开第三间，兄弟拍桌吵到赶人，妈妈拿出老屋的屋契",
  emo="两兄弟一句比一句大声，妈妈从头到尾很平、很累，她一开口全桌安静",
  extra="同桌亲戚：四五个马来西亚华人男女老少，坐在后面，不讲话，只看。",
  pos="妈妈坐在圆桌正中间、正对镜头；志强站在画面左边；志伟在画面右边。三个人不交叉、不换位。",
  scene="马来西亚新村一间老酒楼的包厢，晚上，红色桌布大圆桌、玻璃转盘，桌上一大盘捞生、几碟菜、茶壶，背后是红灯笼和「福」字的木雕（字看不清）。",
  light="包厢的暖色吊灯从上往下照（光源）；拍桌和急推那一下，人脸一半亮一半暗（光行为）；暖红、深木色（色调）。",
  sound="包厢里隐约的隔壁桌人声；筷子摔在桌上「啪」；手掌拍桌「砰」、碗震动的声音；转盘被按停的声音"),
 dict(id="ai", name="哀《最后一天》", file="哀-最后一天/剧本-v3.md", imgs="FGH", zoom=12,
  one="做了三十年的五金店最后一天，老板哭着把钥匙交给买家，买家是当初讲没钱要退股的拍档",
  emo="老陈和女儿越来越难过，阿成从头到尾轻松、带笑，反差越大越好",
  extra="",
  pos="老陈和女儿站在画面左边的铁闸前；买家阿成从画面右边的车灯里走过来。不交叉、不换位。",
  scene="怡保旧街场一排战前老店屋，晚上，一间五金店的铁闸拉下一半，店里的日光灯还亮着，五脚基上有几个纸箱，右边路边停着一辆车、车头灯开着。店的招牌是看不清字的旧木牌。",
  light="店里冷白的日光灯从铁闸下面透出来（光源）；右边的车头灯从阿成背后打来，他一开始只是剪影，走近才看得到脸（光行为）；冷白、深蓝，夜里很安静（色调）。",
  sound="夜里很安静，远处摩托声；钥匙的金属声；最后铁闸被拉下「哗啦」一声"),
 dict(id="le", name="乐《全茶室》", file="乐-全茶室/剧本-v4.md", imgs="IJ", zoom=20,
  one="一个男人在茶室请全场，因为朋友带他投了一个很稳的，结果全茶室的人都是同一个朋友带的，那个人昨天去了机场",
  emo="全茶室越讲越开心、越来越吵，茶室老板从头到尾很平，他一句话全场安静",
  extra="同桌朋友：一个四十多岁的马来西亚华人男人，穿蓝色 T 恤。Uncle：七十岁的马来西亚华人老伯，白背心、拿着报纸，坐隔壁桌。Aunty：六十岁的马来西亚华人阿姨，花上衣、短卷发，坐后面一桌。其他茶客十来个。",
  pos="Alan 在画面中间的桌子旁（开头站在椅子上，第 3 秒跳下来站在桌子旁）；Uncle 在他左边的隔壁桌；Aunty 在他后面一桌；茶室老板从画面右边端着水走进来。不交叉、不换位。",
  scene="吉隆坡一间老茶室，早上，云石圆桌、木椅、吊扇、墙上的旧瓷砖，桌上是咖啡杯、半生熟蛋、烤面包。墙上的价目牌字是糊的。",
  light="早上的阳光从门口斜斜照进来（光源）；吊扇的影子在桌面上慢慢转（光行为）；暖黄、奶白，老茶室的颜色（色调）。",
  hook="第一格不是静止画面：Alan 已经站在椅子上，一叠紫色钞票正在镜头前面的半空中飘（钞票上的字和图案看不清），他张大嘴笑的脸是近景，他第 0.3 秒就喊出第一句；第 1 秒镜头往后急拉成全景，露出整间茶室和每个人的位置。前 3 秒是全片动作最大、声音最大的地方。",
  sound="茶室的人声、杯碟声、吊扇声；钞票在空中飘的声音、欢呼声；每一句都接着上一句，中间没有空白；最后全场安静，只剩吊扇声"),
 dict(id="xr", name="怒《小人》", file="怒-小人/剧本-v2.md", imgs="KLM", zoom=22,
  one="老板当着全公司赶走跟了他八年的经理，因为助理指证她漏报价，结果电话一响，真正漏报价的是助理",
  emo="老板越骂越大声，Mei Ling 委屈到哭，Kelvin 从头到尾乖巧地笑",
  extra="其他同事：三四个马来西亚华人男女，站在后面的办公位，不讲话，只看。电话里的声音：一个中年男人，免提的声音。",
  pos="老板站在办公桌后面、画面中间；Kelvin 站在老板的右手边（画面右边）；Mei Ling 站在办公桌前面、画面左边。不交叉、不换位。",
  scene="蒲种一间贸易公司的开放式办公室，白天，老板的大办公桌、桌上一叠文件、一个茶杯、一部黑色手机屏幕朝下，背后是文件柜和百叶窗。",
  light="百叶窗透进来一条一条的日光（光源）；急推那一下老板的脸一半在影子里（光行为）；冷灰、白色日光灯，办公室的颜色（色调）。",
  hook="第一格不是静止画面：一叠文件正在半空中散开、朝镜头飞来，老板怒吼的脸是大特写、占满画面，他第 0.3 秒就吼出第一句；第 1 秒镜头往后急拉成中景，露出三个人的站位。前 3 秒是全片动作最大、声音最大的地方。",
  sound="冷气声；纸张在半空散开、落在桌上的声音；Kelvin 还在讲话时手机就在桌上响，中间没有空白；电话免提的声音"),
 dict(id="jk", name="哀《健康》", file="哀-健康/剧本.md", imgs="NO", zoom=13,
  one="一个很漂亮的柜台，太太讲拿最好的套房、他十年没放过假，原来这里是私人医院，十年赚的刚好够付",
  emo="前面像去度假那样轻松，轮椅一出现，轻松一下子变成难过",
  extra="柜台小姐：二十多岁的马来西亚华人女生，头发盘起来，浅灰色制服外套，很有礼貌。护士：三十多岁的马来西亚马来裔女人，戴浅色头巾、穿浅蓝色护士服，推着一张轮椅。",
  pos="老陈和太太站在柜台前、画面左边；柜台小姐在柜台后面、画面右边；护士推着轮椅从画面左后方走进来。不交叉、不换位。",
  scene="一个很漂亮的大堂柜台，白色大理石台面、一大瓶鲜花、暖色吊灯、落地玻璃，前半段看起来像五星酒店；镜头往后拉一点才看到后面的走廊有白色的墙和扶手。柜台上没有任何可读的牌子。",
  light="大堂暖色吊灯从上往下照（光源）；轮椅出现之后，走廊冷白的灯从后面透过来（光行为）；前面暖金、后面冷白（色调）。",
  sound="大堂很安静，轻轻的键盘声；轮椅轮子的声音"),
 dict(id="py", name="乐《朋友》", file="乐-朋友/剧本.md", imgs="PQ", zoom=15,
  one="朋友新屋入伙，讲这间屋你也有份的，因为他帮朋友签了担保，这时银行打来：朋友三个月没供，找他还",
  emo="阿杰从头到尾很热情、很开心，阿伟的笑一点一点僵掉",
  extra="入伙的客人：十来个马来西亚华人男女，拿着纸盘和杯子，在后面聊天。",
  pos="阿杰站在画面左边，搂着站在右边的阿伟，两个人都面向镜头这一侧；客人在他们后面。不交叉、不换位。",
  scene="一间新的双层排屋的客厅，晚上，新沙发、气球、长桌上一只烧猪、一盘咖喱鸡和几支没有标签的透明玻璃瓶汽水，墙上贴着红色的入伙布条（字看不清）。",
  light="客厅的暖白吊灯从上往下照（光源）；阿伟的手机屏幕光打在他脸上（光行为）；暖白、红色、热闹（色调）。",
  sound="客人的笑声和聊天声、杯碟声；手机铃声"),
]

def prompt(f):
    r = rows(f["file"]); sec = r[-1][1]
    p = TOP + f"{sec}秒，9:16竖屏，短剧片段：{f['one']}。整段是一个连续镜头，不剪接。\n" + STYLE.format(emo=f["emo"]) + CARD
    for j, k in enumerate(f["imgs"], 1):
        n, d = LOOK[k]; p += f"{n}（@image{j}）：{d}\n"
    if f["extra"]: p += f["extra"] + "\n"
    p += f"站位全段不变：{f['pos']}\n场景：{f['scene']}\n\n【手持摄影机，跟着情绪推近、摇动；关键时刻急推到脸部特写。第 0.3 秒就有人开口。】\n" + (f"【头 3 秒最重要】{f['hook']}\n" if f.get("hook") else "")
    for a, b, pic, line in r:
        p += f"{a}–{b}s：{pic}。\n"
        if line: p += f"台词：{line}\n"
    p += f"\n光影：{f['light']}\n声音：{f['sound']}；第 {f['zoom']} 秒急推那一下有一声低沉的「咚」（短剧定格音效）。没有配乐。\n" + ZH + NEG
    return sec, p

def node(i, t, x, y, label, config, w=None, h=None):
    n = {"id": i, "type": t, "position": {"x": x, "y": y}, "data": {"label": label, "config": config}}
    if w: n["width"], n["height"], n["style"] = w, h, {"width": w, "height": h}
    return n
def hw(sec, n): return {"model": "happywan", "generationType": "reference-to-video", "qualityMode": "fast", "aspectRatio": "9:16", "resolution": "480p",
                        "duration": str(sec), "fixedLens": False, "generateAudio": True, "multiShot": False, "shotCount": 1, "shotDurations": [sec],
                        "refImageCount": n, "referenceVideoCount": 0, "referenceAudioCount": 0, "elements": [], "status": "idle",
                        "resultUrl": None, "resultUrls": [], "selectedResultIndex": 0, "historyId": None}
GI = {"model": "gpt-image-2", "gptImage2Mode": "t2i", "imageInputCount": 0, "aspectRatio": "16:9", "resolution": "2K", "gptImage2Quality": "high", "status": "idle"}
Ed = lambda s, sh, t, th: {"id": f"e_{s}_{t}_{th}", "source": s, "sourceHandle": sh, "target": t, "targetHandle": th, "type": "deletable"}

NOTE = ("Suyen 2027 大会 · 前段剧 7 支\n\n只搭好了，还没跑。Run 由你自己按。\n照 AHBB 剧情的做法：角色卡 GPT Image 2，影片 HappyWan 480p fast、一镜到底 + 急推。\n\n"
  "跑的顺序：\n1. 先只跑一张角色卡（图C 志强）看效果。\n2. 满意了跑那一支片的其他角色卡，再跑那一支的 HappyWan。\n3. 一支满意了才跑下一支。\n\n"
  "每一排是一支片：左边是角色卡，右边是影片。\n这一段只是影片最前面的剧情，后面接林舒苑老师的内容 + CTA。\n画面不出字：字幕、字卡全部后期加。")
nodes = [node("note", "stickyNote", -560, 0, "使用说明", {"text": NOTE}, 420, 520)]; edges = []; out = ["# 前段剧 7 支 · HappyWan 影片提示词\n", "角色卡 GPT Image 2 → HappyWan 480p fast、9:16、一镜到底。只搭不按 Run。\n"]
for k, f in enumerate(FILMS):
    y0 = k * 1500
    for j, c in enumerate(f["imgs"]):
        y = y0 + j * 420; cid = f"c{c}"; label = f"{f['name']} · 图{c} {LOOK[c][0]} 角色卡"
        nodes += [node(f"{cid}_txt", "textInput", 0, y, label + " · 提示词", {"text": CARDP[c]}), node(f"{cid}_img", "aiImage", 460, y, label, dict(GI))]
        edges.append(Ed(f"{cid}_txt", None, f"{cid}_img", "prompt"))
    sec, p = prompt(f); label = f"{f['name']} · HappyWan 一镜到底（{sec} 秒）"
    nodes += [node(f"{f['id']}_txt", "textInput", 960, y0, label + " · 提示词", {"text": p}), node(f"{f['id']}_vid", "aiVideo", 1420, y0, label, hw(sec, len(f["imgs"])))]
    edges += [Ed(f"{f['id']}_txt", None, f"{f['id']}_vid", "prompt")] + [Ed(f"c{c}_img", "output", f"{f['id']}_vid", f"ref-image-{j}") for j, c in enumerate(f["imgs"], 1)]
    out += [f"## {label}\n", "参考图：" + "、".join(f"图{c} {LOOK[c][0]}" for c in f["imgs"]) + "\n", "```\n" + p + "\n```\n"]
    print(f"{label}: {len(p)} 字 · 图 {list(f['imgs'])}")
open(os.path.join(here, "影片提示词-HappyWan.md"), "w").write("\n".join(out))
if "--check" in sys.argv: sys.exit()

cur = call("get_workflow", workflow_id=WID); cur = cur.get("workflow", cur)
json.dump(cur, open(os.path.join(here, f"canvas-backup-{time.strftime('%m%d-%H%M')}.json"), "w"), ensure_ascii=False)
ran = [n for n in cur.get("nodes", []) if n["type"] in ("aiVideo", "aiImage") and (n["data"]["config"].get("resultUrl") or n["data"]["config"].get("status") not in (None, "idle"))]
if ran: sys.exit(f"画布上已经有 {len(ran)} 个跑过的格子，先不覆盖。")
res = call("save_workflow", workflow_id=WID, name="Suyen 2027 · 前段剧 7 支 · 角色卡 + HappyWan（未 Run）", nodes=nodes, edges=edges)
v = call("validate_workflow", workflow_id=res["workflow_id"])
print("画布: https://studio.aigoal.ai/workflow?id=" + res["workflow_id"], "| 可以跑了吗:", v.get("ready_to_run"))
for e in (v.get("validation") or {}).get("errors") or []: print("  错误:", json.dumps(e, ensure_ascii=False))
for e in (v.get("validation") or {}).get("warnings") or []: print("  提醒:", json.dumps(e, ensure_ascii=False))
