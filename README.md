# ASTRA · 行星发动机与地球迁徙

用 Blender 打开 [ASTRA_Planetary_Engine.blend](ASTRA_Planetary_Engine.blend)。请保留仓库的目录结构，配乐和机械音效分别通过相对路径加载。

工程按 3840 × 2160、60 fps 制作，共 4,686 帧，时长 78.10 秒。建议使用 Blender 5.2.1。仓库保留可编辑工程、源码和合成所需的素材，省略成片、预览与渲染缓存。

## 在 Blender 中查看

场景 01 包含摄影机、灯光、材质和动画。打开时停在第 3,604 帧。按数字小键盘 0 切换相机视角，使用时间线标记跳转。场景 02 允许单独编辑配乐和音效。

| 帧范围 | 镜头 | 主要源文件 |
| --- | --- | --- |
| 1–1455 | 冰原矿区、运载车、斗轮和管廊 | mine.py、mine_refine.py、minefx.glsl |
| 1456–2556 | 喷口、能量臂和七辐发动机点火 | reactor.py、volume.glsl、sparks.py |
| 2557–3309 | 云层、推进阵列和地球夜面 | orbit.glsl、earth/ |
| 3310–4038 | 领航员号主轴、旋转环和前舱 | platform3d.py、coating.py、hull.png |
| 4039–4686 | 地球迁徙和尾流 | migrate.py、orbit.glsl、side_source.mp4 |

## 重建画面

三维场景内的地球用代理球定位。体积云、喷流、粒子和地球表面细节由 [work/nav3](work/nav3) 下的 Python 和 GLSL 程序合成。单独按 F12 只能看到 Blender 场景层。片尾使用 10.8 秒的无声底片作为合成输入，去掉渲染命令中的 --plate 可改用纯 CG 版本。

- [重建步骤](REBUILD.md)包含依赖、测试帧、光照计算与合成命令。重建结果单独写入 outputs 目录。
- [空间站建模笔记](NOTES.md)记录前舱结构和材质处理。
- [素材来源](SOURCES.md)列出地球数据和音画素材的出处。

在仓库根目录运行以下命令可检查时间线、相机、网格、船体贴图和音轨。需先将 Blender 加入 PATH。

~~~powershell
blender --factory-startup -b ASTRA_Planetary_Engine.blend --python-exit-code 1 --python work/nav3/audit.py
~~~
