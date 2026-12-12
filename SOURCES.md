## 地球影像

地球基础图层由以下四张 8192 × 4096 等距圆柱投影贴图叠合，新增的两张数据图见下一节。影像跨越不同年份，云况与光照经过艺术调整。

| 图层 | 资料与处理 |
| --- | --- |
| 日面地形 | NASA Earth Observatory，Reto Stöckli。[Blue Marble: Next Generation](https://science.nasa.gov/earth/earth-observatory/blue-marble-next-generation/base-topography/) 2004 年 8 月含地形明暗的无云底图，从 21600 × 10800 缩采样。 |
| 云系 | NASA Goddard Space Flight Center，Reto Stöckli、Robert Simmon。[Blue Marble 的 MODIS 全球云图](https://science.nasa.gov/resource/blue-marble/)，从 [NASA 原始 TIFF 的存档副本](https://github.com/voltura/voltura-worlds/blob/main/assets/orbit/ATTRIBUTION.md) 转为单通道覆盖度。 |
| 城市灯光 | NASA Earth Observatory，[Black Marble 2016 灰度图](https://science.nasa.gov/earth/earth-observatory/earth-at-night/maps/)，Suomi NPP 卫星 VIIRS 观测数据，Miguel Román、Joshua Stevens。原始分辨率 13500 × 6750。 |
| 水体反光 | 根据 [Natural Earth 的陆地与湖泊矢量数据](https://www.naturalearthdata.com/downloads/10m-physical-vectors/) 生成水体遮罩。比例尺 1∶1000 万。 |

NASA 提供影像数据，未参与影片制作。[NASA 影像使用说明](https://www.nasa.gov/nasa-brand-center/images-and-media/)与 [Natural Earth 公共领域说明](https://www.naturalearthdata.com/about/terms-of-use/)。

# 地球地形与赤道云图

## 地形和海深

`height.png` 是单通道、8 位、8192 × 4096 像素的经纬度等距圆柱投影贴图。左上角为西经 180°、北纬 90°，向右为东、向下为南。按线性数据采样，每级 90 米，像素值 128 表示海平面。换算千米的公式为 `(sample.r * 255.0 - 128.0) * 0.09`。

原始影像由美国国家航空航天局地球观测站的 Jesse Allen 使用英国海洋数据中心提供的 GEBCO_08 全球地形网格制作。采用 [Blue Marble 地形与水深资料](https://science.nasa.gov/earth/earth-observatory/blue-marble-next-generation/topography-bathymetry-maps/)中的 [陆地高程](https://assets.science.nasa.gov/content/dam/science/esd/eo/images/bmng/topography/gebco_08_rev_elev_21600x10800.jpg) 和 [海底深度](https://assets.science.nasa.gov/content/dam/science/esd/eo/images/bmng/bathymetry/gebco_08_rev_bath_21600x10800.jpg)，均为 21600 × 10800 像素。按原图的 0 至 6400 米和 −8000 至 0 米范围还原，面积缩采样后合并量化。极值受原图范围限制，供电影地貌明暗与浅海着色使用，不用于测量或导航。[GEBCO 的来源说明与使用条件](https://www.gebco.net/data-products/gridded-bathymetry/terms-of-use)。

## 印度洋局部云系

`cloud63.png` 是单通道、8 位、4096 × 4096 像素的云层混合权重，取自 2024 年 1 月 13 日 Suomi NPP 卫星 VIIRS 校正反射率真彩色影像。数据由 NASA 全球影像浏览服务 GIBS 提供。范围为东经 55° 至 71°、北纬 8° 至南纬 8°，赤道处每像素约 435 米。[查看同一时段与区域](https://worldview.earthdata.nasa.gov/?v=55,-8,71,8&t=2024-01-13) · [原始 GIBS 请求](https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi?SERVICE=WMS&REQUEST=GetMap&VERSION=1.3.0&LAYERS=VIIRS_SNPP_CorrectedReflectance_TrueColor&STYLES=&CRS=EPSG:4326&BBOX=-8,55,8,71&WIDTH=4096&HEIGHT=4096&FORMAT=image/jpeg&TIME=2024-01-13)。

选用这一日的原因是海面观测较为完整，有细碎积云、层状云和卷云。将海面红通道归一化并调整对比度，计算式为 `clamp((R - 17) / 227, 0, 1)^1.26`，其中 R 为原始红通道的 8 位数值。输出反映画面中可见的云层明暗，不能用作云顶高度或实测云量数据。全局经纬度纹理坐标 `ll` 可用 `(ll - vec2(0.675, 0.5)) * vec2(22.5, 11.25) + 0.5` 转到本图。

## 光照与色彩参考

[NASA DSCOVR / EPIC 自然色观测](https://epic.gsfc.nasa.gov/archive/natural/2025/03/21/jpg/epic_1b_20250321073922.jpg)的中心位于东经约 68.8°、北纬约 6.8°，用于参照印度洋色调、大气边缘与远距离云层反差。[EPIC 的自然色处理说明](https://epic.gsfc.nasa.gov/about)。该观测仅作视觉参考。

制作采用不同时期的观测资料，未重现特定时刻的全球天气。NASA、GEBCO、IHO 与 IOC 未参与制作，也未为作品背书。[NASA 影像使用说明](https://www.nasa.gov/nasa-brand-center/images-and-media/)。


## 声音

music.wav 为用户提供的 60 秒来稿的音乐剪辑，可能含原有混音。音效轨由 audio.py 合成。side_source.mp4 仅保留用户提供的 10.8 秒片尾视频流，未保留原声音轨。画面及声音随工程提供用于本次审看和复现。
