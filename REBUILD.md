# ASTRA · 复现和修改

## 先看一帧

克隆仓库或解压到独立工作目录，在解压包根目录执行命令。下文使用 Windows PowerShell。将 python、blender、ffmpeg 和 ffprobe 加入 PATH，或替换为对应的可执行文件路径。实际环境为 Blender 5.2.1、Python 3.12.7、支持 OpenGL 4.5 与 OptiX 的 NVIDIA RTX 4060，以及含 NVENC、CUDA 解码的 FFmpeg。字卡使用系统楷体、Arial Narrow，对照图用 Consolas Bold。系统字体、软件及逐帧 EXR 缓存不在包内。

以下试帧直接渲染全球发动机，不依赖 Blender 导出的网格。生成文件位于 work/nav3。

```powershell
python -m pip install -r requirements.txt
python work/nav3/render.py --height 1080 --frames 45.60 47.65 49.75 51.82 --name Array
```

## 只改领航员号

用下方命令块中的 $w 和 $scene 定义路径，运行 build.py 后可用 `python work/nav3/render.py --height 1080 --samples 6 --ms 4 --frames 57.35 58.80 60.05 62.85 67.25` 试帧。需要光照合成时，运行 3309 到 4038 的 pathtrace.py 命令，再运行包含 --name Navigator 和 --pt 的 render.py 命令。仅封装节选可在解压根目录执行以下命令。

```powershell
python -c "import sys; sys.path.insert(0,'work/nav3'); import master as m; m.OUT.mkdir(parents=True,exist_ok=True); m.excerpt(m.chapter('Navigator'))"
```

hull.png 是程序生成的四通道材质数据。可在 makehull.py 改变面板结构或随机种子，重新生成图片后运行 build.py 即可打包进 Blender。coating.py 负责 Blender 的贴图、凹凸和反射设置，solid.glsl 负责合成时的表面和高光。两者分别读取同一张贴图。

## 重建主片

仓库包含剪好的音乐与音效、混音、去声后的侧视素材。无需两段原视频即可重建主片。重建命令直接写入当前目录下的 outputs/ASTRA_Navigator。要保留已有修改请在另一份解压副本操作。处理需要额外磁盘空间存放缓存和中间影片。每个命令成功后再执行下一条。

```powershell
$w = "work/nav3"
$scene = "outputs/ASTRA_Navigator/ASTRA_Navigator.blend"
blender --factory-startup -b --python-exit-code 1 --python "$w/build.py" -- full
blender --factory-startup -b $scene --python-exit-code 1 --python "$w/pathtrace.py" -- 0 1455 540 8
blender --factory-startup -b $scene --python-exit-code 1 --python "$w/pathtrace.py" -- 1455 2556 720 10
blender --factory-startup -b $scene --python-exit-code 1 --python "$w/pathtrace.py" -- 3309 4038 720 14
python "$w/migrate.py"
python "$w/render.py" --height 2160 --cloud 2 --ms 4 --samples 7 --play 0 1455 --name Terrain --pt
python "$w/render.py" --height 2160 --cloud 2 --ms 4 --samples 6 --play 1455 2556 --name Ignite --pt
python "$w/render.py" --height 2160 --cloud 2 --samples 5 --play 2556 3309 --name Sky
python "$w/render.py" --height 2160 --cloud 2 --ms 4 --samples 10 --play 3309 4038 --name Navigator --pt
python "$w/render.py" --height 2160 --cloud 2 --samples 1 --play 4038 4686 --name Coda --plate
python "$w/master.py"
blender --factory-startup -b $scene --python-exit-code 1 --python "$w/review.py"
blender --factory-startup -b $scene --python-exit-code 1 --python "$w/audit.py"
python "$w/validate.py"
```

脚本帧号从 0 起算，区间不含右端点。Blender 从第 1 帧开始，文件 bounce_00001.exr 对应视频时间 0。pathtrace.py 的四个参数依次为起始帧、结束位置、光照层高度、每像素采样数。涉及模型的三段共 3,285 帧。相机、材质、阴影和几何按完整输出画幅计算，部分按分层和子采样合成。快速掠过时增加快门子采样。地面与喷口的体积层按横纵各一半计算，轨道地球与云顶在全尺寸着色。为减少闪烁，光照文件使用固定随机种子和 OptiX 降噪。驱动、显卡和字体差异会影响结果。

`--pt` 读取与镜头匹配的 Cycles EXR 光照。在 build.py 导出网格后，可以先省略该选项预览几何和程序效果。`--clean` 隐藏站名字卡。`--plate` 只作用于侧视段，使用光流生成的 migration 目录。关闭后可得到纯 CG 画面。建议的试帧命令如下。

```powershell
python work/nav3/render.py --height 720 --ms 4 --samples 3 --frames 4.75 12.35 27.4 30.0 32.6 40.8 47.65 59.9 67.2 74.5
```

## 修改三维模型

复制修改后的 .blend 到解压目录的 outputs/ASTRA_Navigator，保留文件名、场景编号和每个首实例对象名的两个空格与 01。下面的命令替代 build.py，按第一个实例导出应用修改器后的局部网格与法线。随后重做相关段落的 pathtrace.py、render.py 及最终封装和验证。再次运行 build.py 会从生成器恢复模型。

```powershell
blender --factory-startup -b outputs/ASTRA_Navigator/ASTRA_Navigator.blend --python-exit-code 1 --python work/nav3/export_edit.py
```

导出器读取 Principled BSDF 的基础色、金属度、粗糙度和发光强度。新增物体、独立实例以及自定义材质节点图需要手工接入。程序从脚本读取相机和实例动画，改动运镜时请同步修改 world.py 等对应脚本并重新生成关键帧与光照。

| 文件 | 内容 |
|---|---|
| mine.py、mine_refine.py、geo.py | 矿区、车辆、斗轮、轨迹和基础几何 |
| reactor.py、platform3d.py | 七辐喷口、十四瓣内衬、空间站及旋转部件 |
| world.py、build.py、finish.py | 时间、摄影机、几何导出、动画和地球预览 |
| pathtrace.py、solid.glsl、mix.glsl | 光照传输、表面、遮挡及合成 |
| minefx.glsl、volume.glsl、sparks.py | 雪尘、碎岩、火幕、核心、放电、粒子轨迹 |
| orbit.glsl、grade.glsl | 云海、喷流阵列、地球、凝结尾迹、字卡和调色 |
| migrate.py、side_source.mp4 | 无声侧视画面及双向光流插帧 |
| render.py、master.py | 快门采样、GPU 绘制、音画封装和 4K 节选 |
| audio.py、review.py | 音乐剪辑、程序音效和 Blender 复查序列 |
| validate.py、audit.py、compare.py | 时间戳、完整解码、工程检查和参考对照 |

## 声音与对照图

music.wav 是这版短片的配乐，fx.wav 是机械与环境音效。mix.wav 是两轨的混音。master.py 会从混音生成本地 AAC 缓存并封装。work/score4/score.py 可接收原始 48 kHz 立体声 PCM32 音乐文件的路径，重新剪辑并对齐 41.4 秒的点火重拍。当前版本已有成套分轨，常规重建可跳过该步骤。可选脚本 audio.py 面向早期配乐方案，运行时请另存现有音轨。

可选的对照图依赖上版主片。下列命令中的 V2.mp4 是此前的 ASTRA_OptiX_4K60.mp4。素材详情见 NOTES.md 和 SOURCES.md。

```powershell
python work/nav3/compare.py --v2 "V2.mp4"
```
