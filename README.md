<p align="center">
  <a href="https://workshop.kurocat.cc/"><img src="./assets/readme/hero.webp" width="100%" alt="KuroCat Workshop 皮肤工坊：把你家的猫捏成桌宠。三花猫、经典小黑猫和暹罗猫趴在键盘上"></a>
</p>

<p align="center">
  为桌面互动小猫 <a href="https://github.com/chanke17/KuroCat"><b>KuroCat</b></a> 打造的皮肤工坊与社区广场。<br>
  用<b>自家猫照片</b>、<b>自己画的小猫图</b>或<b>自由画笔</b>做出专属 <code>.kurocat</code> 皮肤——无需安装，打开网页就能用。
</p>

<p align="center">
  <a href="https://workshop.kurocat.cc/"><b>🎨 打开皮肤工坊</b></a> ·
  <a href="https://workshop.kurocat.cc/#plaza">皮肤广场</a> ·
  <a href="https://workshop.kurocat.cc/#accessories">饰品广场</a> ·
  <a href="https://workshop.kurocat.cc/#keyboards">键盘广场</a> ·
  <a href="https://kurocat.cc/">KuroCat 官网</a>
</p>

<br>

<img src="./assets/readme/section-plaza.svg" width="100%" alt="F1 社区广场：皮肤、饰品、键盘，免费下载与在线试玩">

<p align="center">
  <a href="https://workshop.kurocat.cc/#plaza"><img src="./assets/readme/showcase.webp" width="100%" alt="社区皮肤广场的八款作品：天使小黑猫猫、怪猎呆猫、魔法少女小樱、小豆泥、Brandy 豹猫、柯南侦探猫、万圣夜伯爵、Gemini 哈基米"></a>
</p>

上面每一只都是社区玩家做的，由工坊渲染器实时绘制。广场里还有更多：

- **✨ 皮肤广场**：每款皮肤都能 **7 动作在线试玩**、**在工坊二次编辑**、**一键下载 `.kurocat`**；没传预览图的作品会自动变成 **实时 2.5D 互动卡片**，鼠标悬停就转头看你。
- **🎀 饰品广场**：看中的社区饰品点 **「佩戴到当前小猫」**，立刻戴到你正在捏的猫身上。
- **⌨️ 键盘广场**：小猫脚下那把键盘也能换配色，下载 `.kurokb` 键盘皮肤。

<br>

<img src="./assets/readme/section-make.svg" width="100%" alt="F2 捏一只你的猫：照片、手绘、画笔、图层，全在浏览器里完成">

<p align="center">
  <img src="./assets/readme/workflow.svg" width="100%" alt="捏猫四步：放进你的猫、画笔调花纹、戴上配饰、导出皮肤">
</p>

- **📷 真猫照片**：浏览器本地执行前景分割 + 双边平滑 + 抗阴影 CIE Lab 聚类 + 贝塞尔轮廓拟合，还原自家猫的刘海、白肚皮、三花斑块与瞳色。
- **🎨 手绘 / 板绘猫图**：为自己画的小猫或透明底 PNG 优化——保留平涂原色与清晰色块边界，自动裁掉透明/纯色背景。
- **🖌️ 自由画笔 & ✒️ 钢笔分区**：直接在脸、头顶、身体、尾巴上涂鸦，松手自动拟合成可拖锚点的贝塞尔色块或条纹；支持左右对称镜像和 `Ctrl/⌘ + Z` 撤销重做。
- **🧩 像素图层（v1.6）**：12 个部位都是透明图层，支持裁剪蒙版、Alpha 锁定、正片叠底/滤色/叠加、油漆桶、选区变换与导入图片一键去白底。
- **🎀 配饰贴纸**：18 款内置头顶/脸部/颈部/尾尖装扮，也可上传 PNG / WebP / JPG / SVG 贴纸（自动去纯色底），在 2.5D 画布上拖动、缩放、旋转。
- **📦 严格 `.kurocat` 规范导出**：与 KuroCat 原生 macOS / Windows / Linux 渲染器同步。

照片分析和渲染全部在浏览器本地完成，图片不会上传到任何服务器。

<br>

<img src="./assets/readme/section-submit.svg" width="100%" alt="F3 投稿到广场：Fork + PR 零冲突共建，或者直接填表单">

网页右上角点 **「投稿到广场」**，会自动打包好需要的文件。

**方式一：Fork + Pull Request（推荐，合并后自动上架）**

每位创作者只新增自己的子目录，**不用改 `index.json`，永远不会合并冲突**：

- **🐱 皮肤** → `community/<英文slug>/`：`skin.kurocat`（≤ 2 MB）、`meta.json`，可选 `preview.gif/webp/png`（≤ 5 MB，不放则自动实时 2.5D 预览）
- **🎀 饰品** → `community-accessories/<英文slug>/`：`accessory.png`（透明底，≤ 1 MB，建议 ≤ 1024×1024）、`meta.json`
- **⌨️ 键盘** → `community-keyboards/<英文slug>/`：`keyboard.json`（≤ 128 KB）、`meta.json`，可选一张预览图

提 PR 后 GitHub Actions 会运行 `node scripts/validate-community.mjs` 校验；合并到 `main` 后自动重建索引并部署。字段说明见 [community/README.md](./community/README.md)。

**方式二：不会用 Git？直接填表单**

[🐱 投稿皮肤](https://github.com/chanke17/KuroCat-Workshop/issues/new?template=submit-skin.yml) · [🎀 投稿饰品](https://github.com/chanke17/KuroCat-Workshop/issues/new?template=submit-accessory.yml) · [⌨️ 投稿键盘](https://github.com/chanke17/KuroCat-Workshop/issues/new?template=submit-keyboard.yml)

<br>

<img src="./assets/readme/section-desktop.svg" width="100%" alt="带回桌面：导出 .kurocat，拖进 KuroCat 立刻换装">

1. 在工坊点 **「导出 .kurocat」**，或在广场点 **「下载 .kurocat」**；
2. 桌面右键小猫 → **「猫咪皮肤 🐱 → 导入皮肤…」** 打开「换装间」，把文件拖进去（也可以直接双击 `.kurocat`）；
3. 导入的皮肤存在系统用户数据目录，**KuroCat 升级不会丢**；随时可在「猫咪皮肤 → 打开皮肤文件夹（备份）」里备份。

还没装 KuroCat？去 [kurocat.cc](https://kurocat.cc/) 免费下载（[English](https://kurocat.cc/en/) · [OBS 直播指南](https://kurocat.cc/obs-guide/)）。

<br>

## 本地运行

纯静态 HTML / CSS / JS，零构建依赖：

```bash
git clone https://github.com/chanke17/KuroCat-Workshop.git
cd KuroCat-Workshop

# 校验社区投稿并重建广场索引（需 Node.js >= 18）
node scripts/validate-community.mjs
node scripts/build-plaza-index.mjs

# 本地预览，然后打开 http://127.0.0.1:8765/
python3 -m http.server 8765
```

AI Agent 投稿请看 [投稿指南](https://workshop.kurocat.cc/#guide)。README 配图的生成脚本在 [`assets/readme/source/`](./assets/readme/source/)。

## 开源协议

[MIT License](./LICENSE)
