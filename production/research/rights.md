# 素材与署名

项目原创代码使用 [MIT 许可证](../../LICENSE)。影片、场景及图像的授权范围见[项目首页](../../README.md)。以下素材和工具各自保留原许可。

本片的宫城、地形、建筑和角色由制作脚本生成。现代场景控制点参考 [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright) 的 [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) 地图数据。详见[空间依据](history.md)，本项目未附地图数据库。

## 纹理与天空

使用 [Poly Haven 材质库](https://polyhaven.com/textures)的 [CC0 资产许可](https://polyhaven.com/license)。仅将公开材质文件用于三维表面。源文件位于 assets/textures，保留 1K 漫反射、OpenGL 法线和粗糙度各一份。工程的尺度来自南京基址推演，这些实拍纹理只提供微观质感。材质图不作为南京出土建筑材料的证据。

|素材与原始页面|作者与处理者|使用范围|
|---|---|---|
|[Rock Pitted Mossy](https://polyhaven.com/a/rock_pitted_mossy)|Dimitrios Savva、Rico Cilliers|石础风化|
|[Castle Brick 01](https://polyhaven.com/a/castle_brick_01)|Rob Tuytel|Blender 砖墙与备选纹理|
|[Stone Pavers](https://polyhaven.com/a/stone_pavers)|Amal Kumar|宫庭铺石|
|[Rough Wood](https://polyhaven.com/a/rough_wood)|Rob Tuytel|朱漆木构|
|[Worn Rock Natural 01](https://polyhaven.com/a/worn_rock_natural_01)|Rob Tuytel、Dimitrios Savva|台阶、栏板、拱券与墁地颗粒|
|[Seaworn Stone Tiles](https://polyhaven.com/a/seaworn_stone_tiles)|Dimitrios Savva|旧版石板御道，第五版保留备用|
|[Concrete Moss](https://polyhaven.com/a/concrete_moss)|Rob Tuytel|Blender 墙面|
|[Rock Surface](https://polyhaven.com/a/rock_surface)|Amal Kumar|铺石、局部瓦面与植被噪声|
|[Worn Brick Wall](https://polyhaven.com/a/worn_brick_wall)|Amal Kumar|城砖|
|[Brick Floor 003](https://polyhaven.com/a/brick_floor_003)|Rob Tuytel、Dimitrios Savva|旧版院地，第五版保留备用|
|[Grass Path 2](https://polyhaven.com/a/grass_path_2)|Rob Tuytel|草甸地表|
|[Stone Tiles 03](https://polyhaven.com/a/stone_tiles_03)|eye-candy.xyz|铺地备选|

使用 [源文件记录](textures.json) 可核对每个文件的下载地址与 SHA-256。原图已经随包附上，重建影片不需要重新下载。

Greg Zaal 的 [Pink Sunrise](https://polyhaven.com/a/pink_sunrise) 由 Poly Haven 以 [CC0](https://polyhaven.com/license) 发布。[天空记录](sky.json) 包含原始文件来源和 SHA-256。电影使用整张环境图的上半球。

## 声音与字形

环境、配乐和拟音由项目合成。旁白用 Qwen3-TTS 1.7B CustomVoice 的 4 位量化版本地合成，选用 Uncle_Fu 预设男声。发行输入包提供四条制作音轨，不含模型权重。分句字幕使用 macOS 的 Songti SC，片名遮罩用 Songti SC 和 Baskerville 制作。没有分发字体文件。

## 工具

项目使用 Blender 5.3.1、Apple Metal、Clang、Python、NumPy、Pillow、SciPy 和 FFmpeg。随包代码不包含这些工具的程序或依赖缓存。
