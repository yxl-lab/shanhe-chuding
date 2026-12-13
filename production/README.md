# 《山河初定》制作工程

想先看奉天殿初现，可以直接从 [V8 发行页](https://github.com/yxl-lab/shanhe-chuding/releases/tag/v8.0.0) 下载 Blender 主工程，跳到第 **1,873 帧**，按数字键盘 0 进入摄影机。这个机位对应成片的 01:18。摄影机从离地 37 厘米处升起，九秒后越过朝班，视线落在奉天殿屋脊上。

本目录提供两条共用几何与动画的制作路径。

| 想做什么 | 建议入口 | 结果 |
| --- | --- | --- |
| 改机位、灯光、材质或表演 | 在 Blender 中打开主工程 | 可编辑的 EEVEE 场景。混音、分轨和字幕文本保存在数据块中，时间线没有铺音轨 |
| 重建可编辑场景 | 下文第 1、2 步 | 用脚本生成场景并导出 Blender 主工程，可另建步态与表演控制工程 |
| 按正片流程重渲 | 下文第 1、3、4 步 | 自编 Metal 渲染器绘制画面，FFmpeg 混流并合成中文字幕。无需先导出 Blender 文件 |

EEVEE 的水面、景深、阴影和色调与正片有差别。正片用两台摄影机的画面叠化完成古今衔接，Blender 工程中可见性按帧切换。手工在 Blender 内修改的网格和材质须在 Blender 里重渲。Metal 渲染器读取脚本生成的几何、动画和材质数据。

## 1. 准备输入并生成场景

所有命令均从仓库的 `production/` 目录运行。脚本会覆盖同名输出。请在独立副本里操作，给后续渲染、分卷、Blender 导出和检查图预留空间。制作时按约 25 GiB 规划，不含完整流体缓存。

下载 [shanhe-inputs-v8.zip](https://github.com/yxl-lab/shanhe-chuding/releases/download/v8.0.0/shanhe-inputs-v8.zip)。文件大小为 238,141,447 字节，SHA-256 为 `f2878302ac6ddbaf5ea799b41e60c255731401397c661e01beae673e10c8a2e5`。将压缩包解到本目录，让内含的 `assets/` 与仓库里的同名目录合并。请保留已有的五个字幕和章节文件。

原版使用 macOS、Python 3.12、NumPy 2.3.5 和 Pillow 13.0.0。以下命令适用于 macOS 的终端，下载路径可自行调整。

```bash
cd production
unzip "$HOME/Downloads/shanhe-inputs-v8.zip" -d .
shasum -a 256 -c inputs.sha256
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
source ./env.sh
bash scripts/build-scene.sh
```

[输入清单](inputs.sha256)校验 44 个文件，包括 12 组各三张 1K 贴图、晨空 HDR、两份 FLIP 高度场、四条音频和一张片名字形遮罩。脚本先按 150 秒的剪辑重排 25 句字幕，再生成飞鸟、宫城、角色、镜头和前景枝叶。下一步使用的 `assets/city.*` 包括场景网格、批次、骨架变换、双机位轨迹和灯光时钟。

在新终端中重新激活虚拟环境并运行 `source ./env.sh`。如有多个版本，在加载环境前设置 `PY`、`BLENDER`、`FF` 为对应可执行文件的完整路径。Blender 通过其内置 Python 运行导出脚本。其他系统可以先打开独立工程，Metal 流程需要 macOS。这里没有测试 Windows 或 Linux 上的重建。

## 2. 导出 Blender 主工程和人物

原版使用 Blender 5.3.1。脚本默认查找 macOS 的应用程序目录，也可以通过 `BLENDER` 指定安装位置。

```bash
bash scripts/blender.sh
bash scripts/actors.sh
```

第一条命令生成 `blender/山河初定.blend` 并重新打开检查，结果见本机的 `qa/reopen.log`。第二条可选，导出 `入朝主角_步态.blend` 与 `入朝主角_表演调整.blend`。主角的第 625 至 1,056 帧对应东掖门一段。主工程包含 93 名绑定角色，另有 196 名静候人物按排组织。后者没有独立骨架。

如需将修改的摄影机交给 Metal，[reframe.py](scripts/reframe.py) 可将居中、水平的透视相机和叠化权重写入 `tmp/retake/`。只调整人物骨架则参考 [recapture.py](scripts/recapture.py)，它会另写 `tmp/pose/`。这两种导出分别生成一套数据。正片渲染脚本默认使用 `assets/city`，试拍时需将传给 `bin/lens` 的前缀改为相应目录中的 `city`。

## 3. 在 macOS 上试拍与渲染

需要支持 Metal 的 Mac、Apple Clang 以及具备 libx264、libass 和 AAC 的 FFmpeg。还要确认系统已安装 Songti SC，否则字幕可能回退或缺字。原制作环境使用 imageio-ffmpeg 0.8.2 附带的 FFmpeg 9.0。已有合适版本可以直接设置 `FF`，否则在虚拟环境里安装该包，并重新加载环境。

```bash
python -m pip install imageio-ffmpeg==0.8.2
unset FF
source ./env.sh
bash scripts/prepare-metal.sh
shasum -a 256 -c rebuild.sha256
"$PY" scripts/proof.py scene 8,26,44,51,78,82.5,100,127,147 1280 416 3 4096
```

[重建校验表](rebuild.sha256)记录了原版 14 个产物的 SHA-256。公开源码在独立目录中从输入包重建了这 14 项，字幕、PBR、飞鸟、枝叶和宫城几何动画与原版逐字节一致。复验范围截至 CPU 生成的数据，未重新运行 GPU 渲染和 Blender 导出。更改模型、脚本、版本和计算平台后，摘要可能变化。

先看 `previews/scene/contact.jpg` 的九个时间点。它们是独立试帧，连续渲染才启用相邻帧稳定处理。想检查光照时，可以运行 `"$PY" scripts/pass5.py`，它会输出八个机位的素模、法线、日照和高光诊断图。

```bash
bash scripts/render.sh
```

默认以 5120 × 2880 采样，缩至 3840 × 2160，24 fps，共 3,600 帧。八卷画面分别输出干净版与带字版。八个带字分卷到齐后，[混流脚本](scripts/mux.sh)自动合成 `deliverables/山河初定_V8_中文字幕_3840x2160.mp4`，保留[七个章节](assets/chapters.ffmeta)、普通话旁白混音和无旁白的音乐环境轨。两条音轨均为 48 kHz 双声道。

局部返工可用 `START=3 END=3 bash scripts/render.sh` 重拍第三卷。帧号从 0 开始，分卷边界依次是 0、480、1056、1536、1872、2208、2616、3048 和 3600。已有其他带字卷时会自动重新合片，因此更改时间线、全片调色或字幕式样后请重新渲染全部八卷。

## 4. 核对镜头、步态和字幕

```bash
"$PY" scripts/motion7.py
"$PY" scripts/rig4timing.py assets/city
"$PY" scripts/rig4fit.py assets/city
bash scripts/verify.sh
```

前三条在生成场景后即可运行。最后一条需要完成正片和两套分卷，会检查视频时间戳、章节、音轨、字幕入出帧和画面差分。25 句中文应占 2,155 帧，可用 `qa/finalcc8.jpg` 目检。阈值针对原版字幕和时长设定，改词或更换字体时需重新判断。公开包未附完整中间帧和历史检查日志。

## 进一步修改

- [运镜与剪辑](scripts/track.py)按秒组织了 18 段镜头。程序第 0 帧对应 Blender 第 1 帧。前 20 秒是同一条弧形推进，14.25 至 16.75 秒将同一方石础的两个年代按局部坐标叠合。
- [FLIP 解算](scripts/fluid.py)和[高度采样](scripts/capture.py)可用于重新模拟水面。原片的内河有 204 个高度样本，石洼有 104 个。两份高度场已放进输入包。正片读取表面高度及坡度，Blender 将它们嵌入[绝对形态键](scripts/hydroblend.py)。
- [字幕脚本](scripts/captions7.py)根据 `zh.srt` 和 `zh.ass` 生成[分句字幕](assets/audio/zh7.srt)及[烧录样式](assets/audio/zh7.ass)。单独修改生成的文件会在下次构建时被覆盖。片名可用 [type.py](scripts/type.py) 重做，需要 macOS 的 Songti 和 Baskerville。输入包已有成品遮罩。
- 四条 WAV 包含两条发行混音和独立的 `DX_v7` 人声、`ME_v7` 环境音乐。V8 沿用这次录音与剪辑。输入从最终音频开始，不含语音模型或训练资料。脚本文件名中的数字也保留了工具首次加入项目时的版本。

### 可选的流体重算

在新的制作副本中运行。烘焙会创建独立的 Blender 模拟工程和大体积网格缓存。采样会替换副本里的同名高度场，因此请保留原始输入包。它调用 macOS 上的 Clang 编译采样器，另需 SciPy。

```bash
"$PY" -m pip install scipy
bash scripts/bake.sh river 192 204 blender/sim/river
bash scripts/bake.sh pool 104 104 blender/sim/pool
"$PY" scripts/capture.py river
"$PY" scripts/capture.py pool
```

完成后重新运行所需的 Blender 导出或 Metal 渲染。求解器版本和并行计算可能改变结果。

## 片场资料

[宫城轴线与古今对照图](research/axis.svg) · [空间尺度依据](research/history.md) · [史料与推演台账](research/evidence.md) · [公服研究](research/clothes.md) · [素材与署名](research/rights.md)

![南京宫城轴线与古今对照图](research/axis.svg)
