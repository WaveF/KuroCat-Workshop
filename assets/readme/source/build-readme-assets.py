#!/usr/bin/env python3
"""生成 README 的视觉素材（assets/readme/*）。

视觉语法与官网 kurocat.cc 保持一致：荧光青柠舞台 + 墨黑 + 奶白键帽 + 橙色回车键，
标题字体为 ZCOOL KuaiLe（中文）与 Sour Gummy 900（拉丁），在 SVG 中转成路径，
因此 GitHub 上不依赖任何网络字体。

依赖：
  pip install fonttools pillow
  字体（OFL，来自 github.com/google/fonts）：
    ofl/zcoolkuaile/ZCOOLKuaiLe-Regular.ttf
    ofl/sourgummy/SourGummy[wdth,wght].ttf
  小猫图层：先用 export-cats.mjs 渲染社区皮肤

用法：
  python3 assets/readme/source/build-readme-assets.py \
      --fonts /path/to/fonts --cats /path/to/cats [--chrome chromium]
"""
import argparse
import os
import shutil
import subprocess
import tempfile
from html import escape

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
OUT = os.path.join(ROOT, 'assets', 'readme')

# ---- 冻结的视觉规格 ----
STAGE = '#C9F240'
STAGE_GLOW = '#E2FA8F'
STAGE_EDGE = '#A8D21F'
INK = '#161618'
INK_SOFT = '#2F3A0E'
CAP = '#F7F6F0'
CAP_SIDE = '#D9D5C5'
ENTER = '#F6B229'
ENTER_SIDE = '#D18F13'
SYS_FONT = "-apple-system, BlinkMacSystemFont, 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', 'Segoe UI', 'Noto Sans CJK SC', sans-serif"


class Type:
    """把文字排成 SVG 路径：ASCII 用 Sour Gummy，其余用 ZCOOL KuaiLe。"""

    def __init__(self, font_dir):
        self.cjk = TTFont(os.path.join(font_dir, 'ZCOOLKuaiLe-Regular.ttf'))
        self.latin = TTFont(os.path.join(font_dir, 'SourGummy[wdth,wght].ttf'))
        for f in (self.cjk, self.latin):
            f._cmap = f.getBestCmap()
            f._glyphs = f.getGlyphSet()
            f._upm = f['head'].unitsPerEm

    def _font_for(self, ch, latin):
        if latin and ord(ch) < 128 and ord(ch) in self.latin._cmap:
            return self.latin
        return self.cjk

    def width(self, text, size, latin=True):
        w = 0
        for ch in text:
            f = self._font_for(ch, latin)
            w += f._glyphs[f._cmap[ord(ch)]].width * size / f._upm
        return w

    def path(self, text, size, x, y, latin=True, tracking=0):
        """返回 (path d, 总宽度)。y 为基线。"""
        parts = []
        cx = x
        for ch in text:
            f = self._font_for(ch, latin)
            g = f._glyphs[f._cmap[ord(ch)]]
            s = size / f._upm
            pen = SVGPathPen(f._glyphs)
            g.draw(TransformPen(pen, (s, 0, 0, -s, cx, y)))
            parts.append(pen.getCommands())
            cx += g.width * s + tracking
        return ' '.join(p for p in parts if p), cx - x


def svg_open(w, h, title, desc):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title desc">\n'
        f'  <title id="title">{escape(title)}</title>\n  <desc id="desc">{escape(desc)}</desc>\n'
    )


def stage_bg(w, h, rx=28, gid='stage', cx=0.62, cy=0.45):
    return (
        f'  <defs><radialGradient id="{gid}" cx="{cx}" cy="{cy}" r="0.75">'
        f'<stop offset="0" stop-color="{STAGE_GLOW}"/><stop offset="0.55" stop-color="{STAGE}"/>'
        f'<stop offset="1" stop-color="{STAGE_EDGE}"/></radialGradient></defs>\n'
        f'  <rect width="{w}" height="{h}" rx="{rx}" fill="url(#{gid})"/>\n'
    )


def enter_glyph(cx, cy, s, color=INK):
    """回车键 ↵ 图形（字体里没有，手绘）。"""
    return (
        f'<path d="M{cx + 0.32 * s} {cy - 0.34 * s} V{cy + 0.08 * s} H{cx - 0.3 * s}" fill="none" stroke="{color}" '
        f'stroke-width="{0.13 * s}" stroke-linecap="round" stroke-linejoin="round"/>'
        f'<path d="M{cx - 0.12 * s} {cy - 0.12 * s} L{cx - 0.34 * s} {cy + 0.08 * s} L{cx - 0.12 * s} {cy + 0.28 * s}" '
        f'fill="none" stroke="{color}" stroke-width="{0.13 * s}" stroke-linecap="round" stroke-linejoin="round"/>'
    )


def keycap(t, x, y, w, h, label=None, rot=0, face=CAP, side=CAP_SIDE, depth=10, label_size=None, enter=False):
    """官网同款悬浮键帽：阴影 + 侧壁 + 顶面 + 标签。"""
    rx = min(w, h) * 0.2
    out = [f'<g transform="translate({x} {y}) rotate({rot} {w / 2} {h / 2})">',
           f'<rect x="4" y="{depth + 8}" width="{w}" height="{h}" rx="{rx}" fill="{INK}" opacity="0.10"/>',
           f'<rect y="{depth}" width="{w}" height="{h}" rx="{rx}" fill="{side}"/>',
           f'<rect width="{w}" height="{h}" rx="{rx}" fill="{face}"/>']
    if enter:
        out.append(enter_glyph(w / 2, h / 2, min(w, h) * 0.62))
    elif label:
        size = label_size or h * 0.36
        lw = t.width(label, size)
        d, _ = t.path(label, size, (w - lw) / 2, h / 2 + size * 0.36)
        out.append(f'<path d="{d}" fill="{INK}"/>')
    out.append('</g>')
    return ''.join(out)


def cat_icon(x, y, s, color):
    """favicon 的猫头轮廓，用在胶囊标签里。"""
    k = s / 64
    return (
        f'<g transform="translate({x} {y}) scale({k})"><path d="M16 24 14 10l12 8h12l12-8-2 14c4 6 4 18 0 24-4 7-10 10-18 10S18 55 14 48c-4-6-4-18 2-24Z" '
        f'fill="{color}"/><ellipse cx="24" cy="36" rx="4.2" ry="7.6" fill="{INK}"/><ellipse cx="40" cy="36" rx="4.2" ry="7.6" fill="{INK}"/></g>'
    )


# ---------------------------------------------------------------- section headers
SECTIONS = [
    ('section-plaza', 'F1', '社区广场', '皮肤 · 饰品 · 键盘，免费下载与在线试玩'),
    ('section-make', 'F2', '捏一只你的猫', '照片、手绘、画笔、图层，全在浏览器里完成'),
    ('section-submit', 'F3', '投稿到广场', 'Fork + PR 零冲突共建，或者直接填表单'),
    ('section-desktop', None, '带回桌面', '导出 .kurocat，拖进 KuroCat 立刻换装'),
]


def build_section(t, slug, key, title, sub):
    w, h = 1200, 132
    s = svg_open(w, h, title, f'KuroCat Workshop 章节标题：{title}。{sub}')
    s += f'  <rect width="{w}" height="{h}" rx="26" fill="{STAGE}"/>\n'
    if key:
        s += '  ' + keycap(t, 40, 18, 88, 88, key, rot=-6, label_size=34) + '\n'
    else:
        s += '  ' + keycap(t, 40, 18, 88, 88, rot=-6, face=ENTER, side=ENTER_SIDE, enter=True) + '\n'
    d, tw = t.path(title, 48, 166, 83)
    s += f'  <path d="{d}" fill="{INK}"/>\n'
    s += (f'  <text x="{166 + tw + 28}" y="80" font-family="{SYS_FONT}" font-size="21" '
          f'fill="{INK_SOFT}">{escape(sub)}</text>\n')
    s += '</svg>\n'
    open(os.path.join(OUT, f'{slug}.svg'), 'w').write(s)


# ---------------------------------------------------------------- workflow
STEPS = [
    ('01', '放进你的猫', ['真猫照片自动取色', '手绘图保留原色']),
    ('02', '画笔调花纹', ['自由画笔 · 钢笔分区', '像素图层 · 混合模式']),
    ('03', '戴上配饰', ['18 款内置配饰', '自定义贴纸 · 广场试戴']),
    ('04', '导出皮肤', ['生成 .kurocat 文件', '拖进桌宠立即换装']),
]


def build_workflow(t):
    w, h = 1200, 300
    s = svg_open(w, h, '捏猫四步', '放进你的猫、画笔调花纹、戴上配饰、导出皮肤四个步骤，以键帽形式从左到右排列。')
    s += stage_bg(w, h, gid='wf', cx=0.5, cy=0.4)
    cw, ch, gap, x0, y0 = 240, 196, 40, 60, 40
    for i, (num, title, lines) in enumerate(STEPS):
        x = x0 + i * (cw + gap)
        last = i == len(STEPS) - 1
        face, side = (ENTER, ENTER_SIDE) if last else (CAP, CAP_SIDE)
        rot = [-1.5, 1.2, -1.0, 1.6][i]
        s += f'  <g transform="translate({x} {y0}) rotate({rot} {cw / 2} {ch / 2})">'
        s += f'<rect x="4" y="18" width="{cw}" height="{ch}" rx="30" fill="{INK}" opacity="0.10"/>'
        s += f'<rect y="10" width="{cw}" height="{ch}" rx="30" fill="{side}"/>'
        s += f'<rect width="{cw}" height="{ch}" rx="30" fill="{face}"/>'
        d, _ = t.path(num, 22, 24, 44)
        s += f'<path d="{d}" fill="{INK}" opacity="0.45"/>'
        d, _ = t.path(title, 34, 24, 104)
        s += f'<path d="{d}" fill="{INK}"/>'
        for j, line in enumerate(lines):
            s += (f'<text x="24" y="{142 + j * 28}" font-family="{SYS_FONT}" font-size="19" '
                  f'fill="{INK}" opacity="0.72">{escape(line)}</text>')
        s += '</g>\n'
        if not last:
            ax = x + cw + 8
            s += (f'  <path d="M{ax} {y0 + ch / 2} h{gap - 16} m-9 -9 l9 9 l-9 9" fill="none" stroke="{INK}" '
                  f'stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/>\n')
    s += '</svg>\n'
    open(os.path.join(OUT, 'workflow.svg'), 'w').write(s)


# ---------------------------------------------------------------- hero (composed raster)
def cat_image(cats, name, x, bottom, width):
    # 统一裁切后的图层尺寸 596×540，键盘底边约在 98% 处
    hgt = width * 540 / 596
    y = bottom - hgt * 0.985
    return f'<image href="{os.path.join(cats, name + ".png")}" x="{x}" y="{y}" width="{width}" height="{hgt}"/>'


def build_hero(t, cats, layout_dir):
    w, h = 1200, 540
    s = svg_open(w, h, 'KuroCat Workshop 皮肤工坊',
                 '把你家的猫捏成桌宠：KuroCat 皮肤工坊，在浏览器里用照片和画笔制作 2.5D 小猫皮肤，并在社区广场分享。')
    s += stage_bg(w, h, rx=32, gid='hero', cx=0.68, cy=0.5)
    # 舞台轨道
    s += f'  <ellipse cx="840" cy="452" rx="322" ry="54" fill="none" stroke="{INK}" stroke-width="2" opacity="0.5"/>\n'
    # 悬浮键帽（放在猫后面）
    s += '  ' + keycap(t, 560, 70, 92, 92, 'Fn', rot=-9) + '\n'
    s += '  ' + keycap(t, 1062, 92, 86, 86, rot=9, face=ENTER, side=ENTER_SIDE, enter=True) + '\n'
    # 三只真实渲染的小猫：后排两只 + 前排经典小黑
    s += '  ' + cat_image(cats, 'sanse-calico', 520, 418, 300) + '\n'
    s += '  ' + cat_image(cats, 'siamese-piccolo', 858, 418, 300) + '\n'
    s += '  ' + cat_image(cats, 'black', 622, 478, 390) + '\n'
    s += '  ' + keycap(t, 1078, 330, 72, 72, 'Esc', rot=-7, label_size=24) + '\n'

    # 左侧标题区
    pill_label = 'KuroCat Workshop'
    pw = t.width(pill_label, 22) + 74
    s += f'  <rect x="64" y="52" width="{pw}" height="46" rx="23" fill="{INK}"/>\n'
    s += '  ' + cat_icon(76, 57, 36, STAGE) + '\n'
    d, _ = t.path(pill_label, 22, 118, 83)
    s += f'  <path d="{d}" fill="{STAGE}"/>\n'
    for i, line in enumerate(['把你家的猫', '捏成桌宠。']):
        d, _ = t.path(line, 88, 60, 206 + i * 104)
        s += f'  <path d="{d}" fill="{INK}"/>\n'
    s += (f'  <text x="66" y="372" font-family="{SYS_FONT}" font-size="23" fill="{INK_SOFT}">'
          f'照片取色 · 自由画笔 · 社区广场</text>\n')
    # 官网同款黑色胶囊
    url = 'workshop.kurocat.cc'
    uw = t.width(url, 24) + 76
    s += f'  <rect x="64" y="404" width="{uw}" height="58" rx="29" fill="{INK}"/>\n'
    s += f'  <circle cx="92" cy="433" r="6" fill="{STAGE}"/>\n'
    d, _ = t.path(url, 24, 112, 442)
    s += f'  <path d="{d}" fill="#FFFFFF"/>\n'
    s += (f'  <text x="66" y="500" font-family="{SYS_FONT}" font-size="18" fill="{INK_SOFT}" opacity="0.85">'
          f'纯前端 · 打开网页就能用 · MIT 开源</text>\n')
    s += '</svg>\n'
    path = os.path.join(layout_dir, 'hero-layout.svg')
    open(path, 'w').write(s)
    return path, w, h


# ---------------------------------------------------------------- showcase wall (composed raster)
WALL = [
    ('angel-black-cat', '天使小黑猫猫', 'lusol'),
    ('dazed-cat', '怪猎呆猫', '359134032'),
    ('sakura-cardcaptor', '魔法少女小樱', '一路向北'),
    ('xiao-douni', '小豆泥', 'KuroCat 彩蛋企划'),
    ('brown-bengal', 'Brandy 豹猫', '睡觉不看表'),
    ('conan-detective-cat', '柯南侦探猫', '一路向北'),
    ('halloween-vampire-count', '万圣夜伯爵', '一路向北'),
    ('gemini-hajimi', 'Gemini 哈基米', '一路向北'),
]


def build_wall(t, cats, layout_dir):
    cols, cw, ch, gx, gy, mx, my = 4, 252, 300, 24, 30, 60, 48
    rows = (len(WALL) + cols - 1) // cols
    w = 1200
    h = my * 2 + rows * ch + (rows - 1) * gy + 10
    s = svg_open(w, h, 'KuroCat 社区皮肤广场作品墙',
                 '八款社区皮肤的真实渲染：' + '、'.join(f'{n}（{a}）' for _, n, a in WALL))
    s += stage_bg(w, h, rx=32, gid='wall', cx=0.5, cy=0.5)
    for i, (slug, name, author) in enumerate(WALL):
        r, c = divmod(i, cols)
        x = mx + c * (cw + gx)
        y = my + r * (ch + gy)
        rot = [-1.4, 1.0, -0.8, 1.3, 1.1, -1.2, 0.9, -1.0][i]
        s += f'  <g transform="translate({x} {y}) rotate({rot} {cw / 2} {ch / 2})">'
        s += f'<rect x="4" y="18" width="{cw}" height="{ch}" rx="34" fill="{INK}" opacity="0.10"/>'
        s += f'<rect y="10" width="{cw}" height="{ch}" rx="34" fill="{CAP_SIDE}"/>'
        s += f'<rect width="{cw}" height="{ch}" rx="34" fill="{CAP}"/>'
        iw = cw - 12
        s += f'<image href="{os.path.join(cats, slug + ".png")}" x="6" y="4" width="{iw}" height="{iw * 540 / 596}"/>'
        nw = t.width(name, 27)
        d, _ = t.path(name, 27, (cw - nw) / 2, 252)
        s += f'<path d="{d}" fill="{INK}"/>'
        s += (f'<text x="{cw / 2}" y="281" text-anchor="middle" font-family="{SYS_FONT}" font-size="18" '
              f'fill="{INK}" opacity="0.6">by {escape(author)}</text>')
        s += '</g>\n'
    s += '</svg>\n'
    path = os.path.join(layout_dir, 'showcase-layout.svg')
    open(path, 'w').write(s)
    return path, w, h


def rasterize(chrome, svg_path, w, h, out_png, scale=2):
    html = os.path.join(os.path.dirname(svg_path), os.path.basename(svg_path) + '.html')
    open(html, 'w').write(
        f'<html><body style="margin:0;background:transparent">'
        f'<object data="{svg_path}" type="image/svg+xml" width="{w}" height="{h}"></object></body></html>')
    subprocess.run([chrome, '--headless=new', '--no-sandbox', '--hide-scrollbars',
                    '--default-background-color=00000000', f'--force-device-scale-factor={scale}',
                    f'--window-size={w},{h}', '--allow-file-access-from-files',
                    f'--screenshot={out_png}', 'file://' + html],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--fonts', required=True)
    ap.add_argument('--cats', required=True)
    ap.add_argument('--chrome', default=shutil.which('chromium') or 'google-chrome')
    ap.add_argument('--keep-layouts', help='把合成用的 SVG 布局另存到此目录')
    args = ap.parse_args()

    t = Type(args.fonts)
    os.makedirs(OUT, exist_ok=True)
    for sec in SECTIONS:
        build_section(t, *sec)
    build_workflow(t)

    cats = os.path.abspath(args.cats)
    layout_dir = args.keep_layouts or tempfile.mkdtemp(prefix='kc-readme-')
    os.makedirs(layout_dir, exist_ok=True)
    for builder, name in ((build_hero, 'hero'), (build_wall, 'showcase')):
        svg, w, h = builder(t, cats, layout_dir)
        png = os.path.join(layout_dir, name + '.png')
        rasterize(args.chrome, svg, w, h, png)
        # 渐变背景用调色板 PNG 会出现色带，WebP 体积小且干净
        Image.open(png).save(os.path.join(OUT, name + '.webp'), quality=92, method=6)
    print('done ->', OUT)


if __name__ == '__main__':
    main()
