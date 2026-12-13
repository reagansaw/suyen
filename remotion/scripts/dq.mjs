// 剧情广告的 content / CTA（src/suyend/）：抽检查图或渲整段。入口是 src/suyend/index.ts，不动 Root.tsx
//   node scripts/dq.mjs stills '[["DqC0006","dq_c_01.0",1.0], ...]'   → out/stills/<名字>.jpg
//   node scripts/dq.mjs render DqC0006 out/dq_c0006.mp4
import path from 'node:path';
import { rmSync, mkdirSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { bundle } from '@remotion/bundler';
import { renderStill, renderMedia, selectComposition } from '@remotion/renderer';
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const [mode, a, b] = process.argv.slice(2), gl = { gl: 'angle' };
const serveUrl = await bundle({ entryPoint: path.join(root, 'src/suyend/index.ts'), publicDir: path.join(root, 'public') });
try {
  if (mode === 'stills') {
    mkdirSync(path.join(root, 'out/stills'), { recursive: true }); const comps = {};
    for (const [id, name, t] of JSON.parse(a)) {
      comps[id] ??= await selectComposition({ serveUrl, id, chromiumOptions: gl });
      await renderStill({ composition: comps[id], serveUrl, output: path.join(root, 'out/stills', name + '.jpg'), frame: Math.round(t * 30), imageFormat: 'jpeg', jpegQuality: 88, chromiumOptions: gl });
      console.log(name);
    }
  } else {
    const composition = await selectComposition({ serveUrl, id: a, chromiumOptions: gl }); let last = 0;
    await renderMedia({ composition, serveUrl, codec: 'h264', crf: 16, outputLocation: path.resolve(b), chromiumOptions: gl, concurrency: Number(process.env.CONCURRENCY || 2), timeoutInMilliseconds: 120000,
      onProgress: ({ progress }) => { if (progress - last >= 0.1) { last = progress; console.log(`${Math.round(progress * 100)}%`); } } });
    console.log('done', b);
  }
} finally { rmSync(serveUrl, { recursive: true, force: true }); }
