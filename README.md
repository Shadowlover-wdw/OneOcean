<p align="center">
  <img src="docs/static/logo_with_title.png" alt="OneOcean logo with title">
</p>

<a href="https://nebulis-lab.github.io/OneOcean/demo/"><img src="https://img.shields.io/badge/Online%20Demo-GitHub%20Pages-0EA5E9.svg?logo=github&logoColor=white" alt="在线演示"></a>
<a href="https://youtu.be/Fz2medRUxwo"><img src="https://img.shields.io/badge/Intro%20Video-YouTube-FF0000.svg?logo=youtube&logoColor=white" alt="介绍视频"></a>
<a href="docs/oneocean_paper.pdf"><img src="https://img.shields.io/badge/Paper-PDF-DC2626.svg" alt="论文 PDF"></a>
<a href="https://zenodo.org/records/18837700"><img src="https://img.shields.io/badge/Dataset-Zenodo-2563EB.svg" alt="Zenodo 数据集"></a>
<a href="https://huggingface.co/datasets/anonymous321123/OneOcean_Environment_Dataset"><img src="https://img.shields.io/badge/Dataset-HuggingFace-F59E0B.svg?logo=huggingface&logoColor=white" alt="HuggingFace 数据集"></a>
<a href="https://holoocean.readthedocs.io/"><img src="https://img.shields.io/badge/HoloOcean-Underwater%20Sim-0F766E.svg" alt="HoloOcean"></a>
<a href="https://marine.copernicus.eu/"><img src="https://img.shields.io/badge/Copernicus-Marine-2563EB.svg" alt="Copernicus Marine"></a>
<a href="https://gdal.org/en/stable/drivers/raster/gtiff.html"><img src="https://img.shields.io/badge/GeoTIFF-Terrain%20Raster-7C3AED.svg" alt="GeoTIFF"></a>
<a href="https://www.gebco.net/"><img src="https://img.shields.io/badge/GEBCO-Bathymetry-1D4ED8.svg" alt="GEBCO"></a>

这是 OneOcean 的官方仓库，包含仿真代码、项目网站、平台指南和交互式演示。

**[项目网站](https://nebulis-lab.github.io/OneOcean/) · [平台指南](https://nebulis-lab.github.io/OneOcean/platform/) · [在线演示](https://nebulis-lab.github.io/OneOcean/demo/)**

**作者：** Shuaijun Liu¹、Qifu Wen²˒³、Xingwei Chen¹、Xinwen Hu⁴、Feiyang You¹、Sijia Chen¹、Ningxin Su¹,*。

¹ 香港科技大学（广州）

² 波士顿大学 · ³ 上海交通大学 · ⁴ 腾讯

*通讯作者：Ningxin Su，[ningxinsu@hkust-gz.edu.cn](mailto:ningxinsu@hkust-gz.edu.cn)。

仓库包含：

- `Data_pipeline/`：海洋环境数据管线与数据集变体生成。
- `OCPNet/`：污染场与洋流感知的污染建模代码。
- `benchmark_core/`：用于论文大表评测的核心定量 benchmark。
- `tracks/oceangym_benchmark/`：OceanGym 与 HoloOcean benchmark，用于场景化水下评测和媒体生成。
- `integrations/ros2/`：可选的 ROS 2 Jazzy 桥接，用于标准机器人中间件集成。
- `docs/demo/`：交互式浏览器演示，随项目网站一起部署。
- `tests/`：benchmark 回归测试。

## 仓库结构

```text
OneOcean/
├── Data_pipeline/
├── OCPNet/
├── benchmark_core/
├── integrations/
│   └── ros2/
├── tracks/
│   └── oceangym_benchmark/
├── tests/
├── tools/
├── docs/
└── DATA_PIPELINE_LOG.md
```

## 环境

基础 Python 依赖见 `requirements.txt`。

说明：
- 数据管线需要在环境中配置 Copernicus Marine 凭证：
  - `COPERNICUSMARINE_USERNAME`
  - `COPERNICUSMARINE_PASSWORD`
- OceanGym benchmark 需要可用的 HoloOcean 和 Ocean 包，该依赖不包含在基础依赖中，需单独安装。
- 行为克隆（BC）训练和 `benchmark_core/` 中的部分本地规划器后端需要额外的机器学习依赖，例如 `torch`。

## 快速开始

### 1. 构建组合环境数据集

```bash
python3 Data_pipeline/run_pipeline.py --overwrite
python3 Data_pipeline/generate_variants.py --which tiny,scene,public --overwrite
```

管线设计理由、深度处理决策和可复现性说明记录在 `DATA_PIPELINE_LOG.md` 中。
公开数据模式、自定义数据校验流程、坐标约定和发布变体定义见 `docs/DATASET_CONTRACT.md`。

在导出前校验生成或自定义的环境产品：

```bash
python3 tools/validate_environment_product.py \
  Data_pipeline/Data/Combined/variants/scene/combined/combined_environment.nc \
  --json-out runs/validation/scene.json
```

### 2. 运行 benchmark core

从组合数据集导出 drift cache：

```bash
python3 -m benchmark_core.cli.export_drift_cache \
  --nc Data_pipeline/Data/Combined/variants/scene/combined/combined_environment.nc \
  --u-var utotal \
  --v-var vtotal \
  --time-index 0 \
  --depth-index 0 \
  --out runs/benchmark_core/_cache/drift_scene_t0_d0.npz
```

运行单个 benchmark 回合：

```bash
python3 -m benchmark_core.cli.run \
  --drift-npz runs/benchmark_core/_cache/drift_scene_t0_d0.npz \
  --task go_to_goal_current \
  --difficulty medium \
  --controller go_to_goal \
  --pollution-model gaussian \
  --n-agents 1 \
  --seed 0 \
  --dynamics-model 6dof \
  --constraint-mode hard \
  --bathy-mode hard \
  --validate
```

运行批量扫描：

```bash
python3 -m benchmark_core.cli.run_matrix \
  --drift-npz runs/benchmark_core/_cache/drift_scene_t0_d0.npz \
  --preset paper_v1 \
  --dynamics-model 6dof \
  --constraint-mode hard \
  --bathy-mode hard \
  --validate
```

运行螺旋升降任务（扩展任务）：

```bash
python3 tools/make_pool_drift_cache.py --out runs/_cache/pool_drift.npz
python3 -m benchmark_core.cli.run \
  --drift-npz runs/_cache/pool_drift.npz \
  --task spiral_motion --difficulty easy --controller go_to_goal \
  --n-agents 1 --seed 0 --dynamics-model 6dof \
  --constraint-mode hard --bathy-mode off
```

### 3. 运行 OceanGym benchmark

渲染基线场景媒体：

```bash
python3 tracks/oceangym_benchmark/render_scene_media.py \
  --preset ocean_worlds_camera
```

导出数据驱动的洋流时间序列：

```bash
python3 tracks/oceangym_benchmark/export_current_series_npz.py \
  --dataset Data_pipeline/Data/Combined/combined_environment.nc \
  --out_npz runs/_cache/data_grounding/currents/cmems_center_uovo.npz
```

运行 OceanGym 任务套件：

```bash
python3 tracks/oceangym_benchmark/run_task_suite.py \
  --preset ocean_worlds_camera \
  --current_npz runs/_cache/data_grounding/currents/cmems_center_uovo.npz \
  --episodes 3
```

## 文档

- `Data_pipeline/README.md`：数据管线用法和数据集组装说明。
- `docs/DATASET_CONTRACT.md`：环境数据模式、自定义数据校验和 NetCDF↔NPZ 往返检查。
- `docs/MODEL_SCOPE.md`：已实现的动力学方程、默认参数、污染探测/汇项和模型限制。
- `docs/LLM_PLANNER_DIAGNOSTICS.md`：已有运行中的规划器有效性、回退、延迟、token 和任务级分析。
- `benchmark_core/README.md`：定量 benchmark 协议和 CLI 用法。
- `tracks/oceangym_benchmark/README.md`：OceanGym benchmark 用法、媒体生成和外部场景说明。
- `integrations/ros2/README.md`：ROS 2 坐标帧、话题、服务、构建和启动约定。
- `docs/`：项目网站和平台页面源码。

## ROV 可视化演示

`docs/demo/rov/` 提供了一个基于 Three.js 的 **公版 BlueROV2 Heavy** 回放页面，用于展示管线巡检轨迹和公版模型。

重新生成回放数据（OneOcean 6DoF 仿真，不依赖任何外部 ROV 代码）：

```bash
python3 tools/export_rov_demo.py --out docs/demo/rov/run.json
```

本地预览：

```bash
cd OneOcean
python3 -m http.server 8000
# 管线巡检回放
# 浏览器打开 http://localhost:8000/docs/demo/rov/?run=run.json
# 螺旋升降回放
# 浏览器打开 http://localhost:8000/docs/demo/rov/?run=spiral.json
```

## 回归测试

```bash
python3 -m pytest -q
```
