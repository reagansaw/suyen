# Suyen 2027 奇门战略大会广告

**素材 / 原片 / 品牌档的 Google Drive 链接一律看 `DRIVE.md`**（拿到新链接也贴回那里，不要另外记一份）。
**哪一支原片是什么看 `原片目录.md`**（写法一律 `[题目] (C0001)`）。
**做内容片前先在 `pipeline/内容片-style.md` 给那一支定 style**，并确认装了 video-craft 版式库插件（`claude plugin marketplace add reagansaw/jingjian`）。

开工前**先完整读 `HANDOFF.md`**，所有规则和流程都在里面（全部是 Reagan 批注过的）。最重要的几条：

- 横版广告只用 C0001–C0048（竖版内容片才用 C0049–C0060，见下面）
- 每支在 1 分钟以内，整支 1.1 倍速
- 字绝对不盖脸：字放人后层，再加护脸层，前景只放离脸远的东西
- 先给分镜检查图，Reagan 点头才渲染
- studio.aigoal.ai 只建画布，不按 Run
- 名字是「林舒苑」（不是林苏妍）

## 竖版内容片（C0049–C0060）
做 Suyen **竖版内容片 / reels**（玫红模板）时，先读 `skills/suyen-content-rose/SKILL.md`。跟横版广告不同：
- 段内停顿删掉 + 1.15 倍（`content/cutlib.py`）
- 不要圆框、不要瞄准框，改用聚光灯
- 一支只用 1 个 B-roll
- 片尾**不要那张整屏粉红 CTA 卡**（`CTA_ON = false`）；改成最后 3.2 秒左下角人后层「正能量」气泡（`CtaBehind`，写在 `suyenc/kit.tsx`，每一集自动有）

## 1:1 上下 banner 版
横版影片要出 1:1（1080×1080，上 banner 换字 + 中间影片不裁 + 下 banner 原图）时，先读 `docs/1比1-上下banner.md`，用 `pipeline/square_banner.py` 做。

## 落地页 / landing page
做 Suyen 的落地页、lead magnet 领取页、webinar 报名页、opt-in / thank you 页时，先读 `skills/suyen-landing/SKILL.md`（照 Canva 文案模板 + suyen2027.aigoal.ai 排版，有 lead-magnet 和 webinar 两个 category）。

## 剧情广告（戏剧开头 → content → CTA）
做 Suyen 的**剧情广告 / 短剧 hook / 前段剧**时，先读 skill `suyen-drama-ad`（`.claude/skills/suyen-drama-ad/SKILL.md`）。东西都在 `剧情/前段剧/`：
- 戏剧只要前 15–30 秒，一集一个情绪、有反转、不要空白；头 3 秒要有台词钩子 + 画面钩子 + 动作钩子
- 每一集都落在「钱留不住」（upsell 是财运），戏剧里不出现大会和老师
- content 先找横版原片，没有才写稿生成（老师补录，或 AI 生成要老师点头）
- CTA 用原片 [报名 CTA] (C0048)，不用烧了字幕的那支
- studio 只搭画布；Reagan 讲「跑《XX》」才跑那一支

## WhatsApp 讯息
写 Suyen 的 WhatsApp 讯息、活动 / webinar 前的预热讯息、提醒讯息时，先读 `skills/suyen-whatsapp/SKILL.md`（7 条预热公式；老师故事和学员案例只用真的，没有就留【待补】）。
