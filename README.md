# Mochi Christmas Tree · 奶龙暗夜星空圣诞树

一棵能在浏览器里 360° 转着看的 3D 圣诞树：整树 64 只黄色奶龙盘旋在松枝上，星空黑穹顶下大片雪花飘落，头顶一束暖柔光打下来。按键盘 `1`–`5`，整棵树会**散开、再合成**成五种形态。

单文件 HTML，不装任何东西，能开浏览器就能玩。

> 本项目基于 [xjsbx8/mochi-tree](https://github.com/xjsbx8/mochi-tree)（MIT）二次创作，视觉与动效改动见下。

## 五种形态（键盘 1–5）

| 按键 | 形态 | 效果 |
| --- | --- | --- |
| `1` | 圣诞树 Tree | 奶龙沿松塔螺旋排列，合成完整圣诞树 |
| `2` | 爱心 Heart | 聚成一颗竖立的爱心 |
| `3` | 散开 Scatter | 全部散落铺在地面 |
| `4` | 星云 Nebula | 悬浮成星云团，中间带相框照片 |
| `5` | 涡旋 Vortex | 拉成上下双环轨道旋转 |

形态之间是弹簧过渡，不是硬切，所以看起来是「散开—合成」的流体运动。

## 改了什么

- **背景**：换成暗夜星空黑，天顶留一束暖柔聚光打下；删掉原作墙上装饰性的拱肋、藻井肋纹、壁面光斑。
- **配色**：浪漫暗夜系 —— 暖金 `#ffd98a` + 玫瑰粉 `#ff7d9c` + 冰蓝 `#9fd8ff`。
- **雪花**：820 片柔边雪花，大片飘落。
- **相框照片**：星云形态里的画框换成照片（暖灯圣诞树 / 烛光窗景 / 金色挂饰 / 雪夜村庄），由 `tools/make_photos.py` 压成 240px 小图内嵌进 `photos.js`。
- **奶龙动作**：新增左右摇摆、周期性翻身、上下点头，不再是静止贴图。
- **镜头**：默认广角，能看到整棵树；星云相框段有一次轻微推近。

## 仓库结构

```
index.html                构建产物（由 GitHub Actions 自动生成，不建议手改）
photos.js                 相框照片（base64 内嵌，生成的）
tools/apply_night.py      构建脚本：拉上游 + 应用改动 + 校验哈希
tools/night_ops.txt       行级改动清单（唯一真相来源）
tools/make_photos.py      生成 photos.js：压图 + base64
.github/workflows/        推送到 main 后自动构建 index.html 并提交
start-windows.bat         Windows 一键起服务
start.sh                  macOS / Linux 起服务
```

`index.html` 本体是上游 570KB 级单文件，所以不在仓库里手写，而是由 `tools/night_ops.txt` 记录的行级改动 + 上游原文件在 Actions 里合成，结果做了 sha256 校验，改错会直接失败而不是产出坏页面。

## 运行

### 在线看

仓库开启 GitHub Pages 后访问：

```
https://JAM-2028.github.io/mochi-christmas-tree/
```

（Settings → Pages → Source 选 `Deploy from a branch` → `main` / `/ (root)`）

### 本地跑

```bash
python3 -m http.server 8080   # 然后打开 http://localhost:8080/index.html
```

Windows 直接双击 `start-windows.bat`。

> 不要用 `file://` 双击打开 `index.html`，浏览器会拦本地纹理与模块加载，必须走 http 服务。

`index.html` 还没生成时，先跑一次：

```bash
python tools/make_photos.py   # 生成相框照片 photos.js（需要 pillow）
python tools/apply_night.py   # 生成 index.html（需要联网取上游文件）
```

首次打开页面需要联网加载 three.js 与 MediaPipe 两个 CDN 资源。

## 怎么玩

1. 点开场蜡封贺卡 → 看到 Merry Christmas 后点任意处融雾入林。
2. 拖动画布转视角，滚轮缩放。
3. 按 `1`–`5` 切形态，看整树散开重组的全过程。

## 换成自己的照片

把四张图放到 `photos/p1.png`…`p4.png`（png / jpg / webp 都行），然后重跑：

```bash
python tools/make_photos.py
```

它会优先读本地文件、压到 240px 宽再内嵌进 `photos.js`。相框会循环用这四张。

## 技术

three.js r128 · 自定义 GLSL 穹顶与柔光 · Canvas 纹理 · Web Audio 拟音 · MediaPipe Hands（可选手势）

## 致谢

原作 [xjsbx8/mochi-tree](https://github.com/xjsbx8/mochi-tree) 由 MochiServe Studio 制作并以 MIT 开源，本项目在其基础上改造视觉与动效。

## License

MIT，见 [LICENSE](LICENSE)。
