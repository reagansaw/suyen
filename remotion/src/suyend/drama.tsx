// 剧情广告的 ② content 和 ③ CTA：老师直版满屏 + 人后大字（skill suyen-drama-ad）
// 做法照 suyen-content-rose：bg → behind（人后大字）→ 抠像人 → 护脸 → 前景（只放胸口）→ 字幕。字全部在安全区 y 250–1250。
// 素材由 .claude/skills/suyen-drama-ad/scripts/prep_teacher.py 产生：public/suyenc/<id>.mp4 + pf/<id>.webm + src/suyenc-face-<id>.json + src/suyend/<id>.json
// BGM 和转场不在这里：cut_episode.py 接整支的时候才加
import React from 'react';
import { AbsoluteFill, Composition } from 'remotion';
import { f, useT, ease, win, LTH, WHITE, useFonts, Sfx, Plate, Hero, faceAt, Chip, Flash, Subs, applyTheme, ROSE_DEEP, CREAM, NAVY } from '../SuyenContent';
import type { Ep, Cam, Sub } from '../SuyenContent';
import FACE_C0006 from '../suyenc-face-dq_c0006.json';
import FACE_CTA from '../suyenc-face-dq_cta.json';
import CUT_C0006 from './dq_c0006.json';
import CUT_CTA from './dq_cta.json';

type Cut = { id: string; speed: number; dur: number; pieces: { raw: number[]; at: number }[] };
// 原片秒 → 成片秒（落在剪掉的地方就贴到下一段的开头）
const mkR = (c: Cut) => (r: number) => {
  for (const p of c.pieces) { if (r < p.raw[0]) return p.at; if (r <= p.raw[1]) return p.at + (r - p.raw[0]) / c.speed; }
  return c.dur;
};
const mkEp = (c: Cut, face: unknown): Ep => ({ id: c.id, dur: c.dur, face: face as any, tail: 0 });
const subsR = (R: (r: number) => number, raw: [string, number, number][]): Sub[] => raw.map(([x, a, b]) => [x, R(a), R(b)]);

// 左上角的小名牌（米黄斜角条，她海报那一款），放在安全区顶
const Tag: React.FC<{ text: string; until: number }> = ({ text, until }) => {
  const t = useT(), u = ease(t, 0.15, 0.45), o = win(t, 0.15, until, 0.01, 0.3);
  return (
    <div style={{ position: 'absolute', left: 0, top: 258, opacity: o, transform: `translateX(${(u - 1) * 700}px)` }}>
      <div style={{ background: CREAM, clipPath: 'polygon(0 0, 100% 0, 93% 100%, 0 100%)', padding: '12px 70px 12px 60px', fontFamily: LTH, fontSize: 34, color: ROSE_DEEP, letterSpacing: '0.1em' }}>{text}</div>
    </div>
  );
};
const Fine: React.FC<{ text: string; at: number }> = ({ text, at }) => {
  const t = useT();
  if (t < at) return null;
  return <div style={{ position: 'absolute', left: 60, width: 960, top: 1212, textAlign: 'center', fontFamily: LTH, fontSize: 25, color: WHITE, opacity: 0.85 * ease(t, at, 0.4), textShadow: '0 2px 8px rgba(0,0,0,0.7)' }}>{text}</div>;
};
// grade = 调色（每个色的 gamma，<1 是提亮那个色）：两支原片灯光不一样时，把偏黄的那支拉回来，接起来才不会跳色
const Shell: React.FC<{ ep: Ep; subs: Sub[]; cam: Cam; shakes?: number[]; behind?: React.ReactNode; sfx?: React.ReactNode; children?: React.ReactNode; grade?: [number, number, number] }> = ({ ep, subs, cam, shakes = [], behind, sfx, children, grade }) => {
  useFonts(); applyTheme(2);
  const g: React.CSSProperties = grade ? { filter: `url(#g-${ep.id})` } : {};
  return (
    <AbsoluteFill style={{ background: '#000' }}>
      {grade && <svg width={0} height={0} style={{ position: 'absolute' }}><filter id={`g-${ep.id}`} colorInterpolationFilters="sRGB"><feComponentTransfer>
        <feFuncR type="gamma" exponent={grade[0]} /><feFuncG type="gamma" exponent={grade[1]} /><feFuncB type="gamma" exponent={grade[2]} /></feComponentTransfer></filter></svg>}
      <AbsoluteFill style={g}><Plate ep={ep} cam={cam} shakes={shakes} layer="bg" /></AbsoluteFill>
      {behind}
      <AbsoluteFill style={g}><Plate ep={ep} cam={cam} shakes={shakes} layer="person" /></AbsoluteFill>
      <AbsoluteFill style={g}><Plate ep={ep} cam={cam} shakes={shakes} layer="face" /></AbsoluteFill>
      {children}
      <Subs subs={subs} yAt={() => 1090} />
      {sfx}
    </AbsoluteFill>
  );
};
// 人后大字：content 是近景，头在中间又高 → 字拆成两半放脸两边（HANDOFF：2027 拆成「20」「27」放在脸两边）
// CTA 她坐着、头顶在 y≈400 → 整行放头顶后面（CY），头只挡到字的下缘
const HY = 450, CY = 365;
// 大字的颜色要跟墙分得开：白墙、米黄墙上不用米黄字（Reagan：「3 天免费」撞色）→ 玫红和藏青
// 脸两边的位置：照大字进场那一刻她的脸在哪里算（之后不跟着晃），再夹在安全区里
const sideX = (ep: Ep, at: number, side: -1 | 1) => Math.max(212, Math.min(868, faceAt(ep, at + 0.3)[0] + side * 335));

/* ---------- ② content ·《全茶室》投资坑：C0006「2027 年真假混，眼前到底是翻倍的转机，还是会让你血本无归的危机」---------- */
const cA = CUT_C0006 as Cut, RA = mkR(cA), epA = mkEp(cA, FACE_C0006);
export const DqC0006: React.FC = () => {
  const END = cA.dur, WEI = RA(20.94);
  const subs = subsR(RA, [['那 2027 年', 12.10, 13.30], ['真假混', 13.72, 14.80], ['眼前到底是', 15.14, 16.78], ['翻倍的转机', 16.78, 18.10], ['还是会让你', 18.40, 19.78], ['血本无归的危机？', 19.78, 21.50]]);
  const cam: Cam = { hits: [RA(12.22), RA(13.72), RA(17.52), WEI], pushes: [[RA(18.40), END, 1.07]] };
  return (
    <Shell ep={epA} subs={subs} cam={cam} shakes={[WEI]}
      behind={<>
        <Hero text="20" at={RA(12.22)} until={RA(13.62)} x={sideX(epA, RA(12.22), -1)} y={HY} size={250} tone="navy" rotY={18} />
        <Hero text="27" at={RA(12.52)} until={RA(13.62)} x={sideX(epA, RA(12.52), 1)} y={HY} size={250} tone="navy" />
        {/* 讲「真假混」时她站在画面右边，右边放不下字 → 三个字直排放左边 */}
        <Hero text="真假混" at={RA(13.72)} until={RA(15.10)} x={235} y={365} size={185} tone="rose" anim="呐喊声波" rotY={18} vertical />
        <Hero text="转" at={RA(17.52)} until={RA(18.40)} x={sideX(epA, RA(17.52), -1)} y={HY} size={290} tone="navy" rotY={18} />
        <Hero text="机" at={RA(17.78)} until={RA(18.40)} x={sideX(epA, RA(17.78), 1)} y={HY} size={290} tone="navy" />
        <Hero text="危" at={WEI} until={END} x={sideX(epA, WEI, -1)} y={HY} size={300} tone="rose" anim="呐喊声波" shake={[WEI]} rotY={18} />
        <Hero text="机" at={WEI + 0.18} until={END} x={sideX(epA, WEI + 0.18, 1)} y={HY} size={300} tone="rose" anim="呐喊声波" shake={[WEI]} />
      </>}
      sfx={<>
        <Sfx at={RA(12.22)} s="综艺咚咚两声鼓点转场音效" /><Sfx at={RA(13.72)} s="咚" /><Sfx at={RA(16.78)} s="叮收银机提示音1" /><Sfx at={RA(17.52)} s="正确" />
        <Sfx at={RA(19.78)} s="咚咚重音心头震" /><Sfx at={WEI} s="猛然一惊" />
      </>}>
      <Chip text="林舒苑 · 奇门遁甲战略导师" at={0.2} until={RA(13.60)} x={540} y={965} tone="cream" size={46} rot={-2} />
      <Chip text="翻倍" at={RA(16.78)} until={RA(18.30)} x={540} y={960} tone="cream" size={70} />
      <Chip text="血本无归" at={RA(19.78)} until={END} x={540} y={960} tone="navy" size={70} rot={3} />
      <Flash at={WEI} color="#C8202E" k={0.35} />
    </Shell>
  );
};

/* ---------- ③ CTA：C0048 定稿剪法，每一集共用 ---------- */
const cB = CUT_CTA as Cut, RB = mkR(cB), epB = mkEp(cB, FACE_CTA);
export const DqCta: React.FC = () => {
  const END = cB.dur, BM = RB(27.90);
  const subs = subsR(RB, [['我为大家准备了', 4.74, 6.08], ['三天完全免费的', 6.08, 8.70], ['2027 年', 8.70, 10.14], ['奇门战略大会', 10.14, 11.75], ['你在 2027 年', 13.60, 15.18], ['那么混乱的', 15.18, 16.56],
    ['赤马红羊年的年代', 16.56, 18.55], ['依然抓准趋势', 18.68, 20.90], ['落实你想要的结果', 21.28, 23.10], ['那么马上报名', 27.20, 29.50], ['我们到时见', 29.70, 31.90]]);
  const cam: Cam = { hits: [RB(6.08), RB(8.70), RB(10.14), RB(16.56), RB(19.40), RB(21.46), BM], pushes: [[BM, END, 1.06]] };
  return (
    <Shell ep={epB} subs={subs} cam={cam} shakes={[RB(16.56)]} grade={[0.92, 0.72, 0.58]}
      behind={<>
        <Hero text="3 天免费" at={RB(6.08)} until={RB(8.60)} x={540} y={CY} size={150} tone="rose" />
        <Hero text="2027" at={RB(8.70)} until={RB(10.10)} x={540} y={CY} size={210} tone="navy" />
        <Hero text="奇门战略大会" at={RB(10.14)} until={RB(13.60)} x={540} y={CY} size={136} tone="rose" anim="呐喊声波" />
        <Hero text="赤马红羊" at={RB(16.56)} until={RB(18.60)} x={540} y={CY} size={150} tone="rose" anim="呐喊声波" shake={[RB(16.56)]} />
        <Hero text="抓准趋势" at={RB(19.40)} until={RB(21.20)} x={540} y={CY} size={150} tone="navy" />
        <Hero text="落实结果" at={RB(21.46)} until={RB(23.10)} x={540} y={CY} size={150} tone="navy" />
        <Hero text="马上报名" at={BM} until={END} x={540} y={CY} size={160} tone="rose" anim="呐喊声波" shake={[BM]} />
      </>}
      sfx={<>
        <Sfx at={RB(6.08)} s="咚" /><Sfx at={RB(8.70)} s="综艺咚咚两声鼓点转场音效" /><Sfx at={RB(10.14)} s="综艺咚" /><Sfx at={RB(16.56)} s="咚咚重音心头震" />
        <Sfx at={RB(19.40)} s="正确" /><Sfx at={RB(21.46)} s="亮一下" /><Sfx at={BM} s="综艺咚" />
      </>}>
      <Chip text="1月8-10日 · Zoom 线上" at={RB(27.20)} until={END} x={540} y={965} tone="cream" size={54} rot={-2} />
    </Shell>
  );
};

export const DramaRoot: React.FC = () => (
  <>
    <Composition id="DqC0006" component={DqC0006} durationInFrames={f(cA.dur)} fps={30} width={1080} height={1920} />
    <Composition id="DqCta" component={DqCta} durationInFrames={f(cB.dur)} fps={30} width={1080} height={1920} />
  </>
);
