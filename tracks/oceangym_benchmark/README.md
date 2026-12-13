# OceanGym Benchmark

本目录包含论文中使用的最终场景化 benchmark。它基于 HoloOcean 打包的水下世界，并叠加：

- 从组合环境数据集导出的数据驱动洋流；
- 污染定位与围控任务；
- 多智能体规模扩展运行；
- 截图、GIF 和 MP4 的媒体生成。

输出写入 `runs/oceangym_benchmark/`，不纳入 git 跟踪。

## 外部依赖

该 benchmark 需要可用的 HoloOcean 客户端以及 Ocean 世界包。本仓库中的代码假设该运行时环境已经存在。

面向 HoloOcean/OceanGym 的主要集成点包括：

- `run_task_suite.py`：benchmark 执行入口。
- `holoocean_patch.py`：场景补丁与智能体插入。
- `scenarios.py`：场景预设和相机/任务配置。
- `export_current_series_npz.py`：从组合数据集到仿真器洋流的桥接。
- `ocpnet_plume.py`：场景化任务使用的污染/羽流耦合。

## 渲染场景媒体

```bash
python tracks/oceangym_benchmark/render_scene_media.py \
  --preset ocean_worlds_camera
```

## 导出数据驱动洋流序列

```bash
python tracks/oceangym_benchmark/export_current_series_npz.py \
  --dataset Data_pipeline/Data/Combined/combined_environment.nc \
  --out_npz runs/_cache/data_grounding/currents/cmems_center_uovo.npz
```

导出的 NPZ 存储：

- `time_ns`
- `depth_m`
- `uo`
- `vo`
- `latitude`
- `longitude`

## 运行任务套件

```bash
python tracks/oceangym_benchmark/run_task_suite.py \
  --preset ocean_worlds_camera \
  --episodes 3 \
  --current_npz runs/_cache/data_grounding/currents/cmems_center_uovo.npz
```

## 后处理媒体

```bash
python tracks/oceangym_benchmark/postprocess_media.py \
  --roots runs/oceangym_benchmark/<run_root>
```

## 一键打包

```bash
bash tracks/oceangym_benchmark/run_hero_bundle.sh
```

## 主要脚本

- `render_baseline_scene.py`：最小场景正确性检查。
- `render_scene_media.py`：多场景媒体采集。
- `run_task_suite.py`：主 benchmark 运行器。
- `run_scaling_sweep.py`：多智能体规模扩展评测。
- `postprocess_media.py`：GIF 和关键帧生成。
- `export_current_series_npz.py`：数据集到洋流序列的导出。
- `scene_provenance.md`：场景来源和许可说明。
