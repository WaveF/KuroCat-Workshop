// 用无头 Chromium 打开 render-cats.html，把渲染结果落盘为透明底 PNG。
// 前置：仓库根目录已运行 `python3 -m http.server 8799`
// 用法：node assets/readme/source/export-cats.mjs <输出目录> <slug,slug,...> [scale]
import { execFileSync } from 'node:child_process';
import { mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';

const [outDir, slugs, scale = '3'] = process.argv.slice(2);
if (!outDir || !slugs) {
  console.error('usage: node export-cats.mjs <outDir> <slug,slug,...> [scale]');
  process.exit(1);
}
const chrome = process.env.CHROME || 'chromium';
const base = process.env.WORKSHOP_URL || 'http://127.0.0.1:8799';
const url = `${base}/assets/readme/source/render-cats.html?slugs=${encodeURIComponent(slugs)}&scale=${scale}`;

const dom = execFileSync(chrome, [
  '--headless=new', '--no-sandbox', '--virtual-time-budget=60000', '--dump-dom', url,
], { encoding: 'utf8', maxBuffer: 512 * 1024 * 1024, stdio: ['ignore', 'pipe', 'ignore'] });

const match = dom.match(/<pre id="out">([\s\S]*?)<\/pre>/);
const text = match[1].replace(/&quot;/g, '"').replace(/&amp;/g, '&').replace(/&lt;/g, '<').replace(/&gt;/g, '>');
const result = JSON.parse(text);

mkdirSync(outDir, { recursive: true });
for (const [slug, data] of Object.entries(result)) {
  if (!data.startsWith('data:image/png;base64,')) {
    console.error(`${slug}: ${data}`);
    continue;
  }
  const file = join(outDir, `${slug.replace(/^@/, '')}.png`);
  writeFileSync(file, Buffer.from(data.split(',')[1], 'base64'));
  console.log(file);
}
