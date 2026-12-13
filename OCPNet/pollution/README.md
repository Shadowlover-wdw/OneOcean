# OCPNet 污染工具

本目录包含 Agent J 使用的稳定污染工具：

- `runner.py`：使用 `PollutionModel3D` 的合成三维扩散运行。
- `viz.py`：数据集分析和图/GIF 导出。
- `cli.py`：统一命令行入口。

## 命令

在仓库根目录执行：

```bash
# 激活已安装 xarray/netCDF4/matplotlib 的环境。
PYTHONPATH=. python -m OCPNet.pollution.cli run-synthetic
```

```bash
PYTHONPATH=. python -m OCPNet.pollution.cli render-currents \
  --nc-path Data_pipeline/Data/Combined/variants/scene/combined/combined_environment.nc
```

```bash
PYTHONPATH=. python -m OCPNet.pollution.cli analyze-nc \
  --nc-path Data_pipeline/Data/Combined/variants/scene/combined/combined_environment.nc
```

```bash
PYTHONPATH=. python -m OCPNet.pollution.cli run-dataset-suite \
  --nc-path Data_pipeline/Data/Combined/variants/public25_japan_surface/combined/combined_environment.nc
```

```bash
PYTHONPATH=. python -m OCPNet.pollution.cli run-dataset-multi \
  --nc-path Data_pipeline/Data/Combined/variants/public25_japan_surface/combined/combined_environment.nc
```

```bash
PYTHONPATH=. python -m OCPNet.pollution.cli run-dataset-multi-suite \
  --nc-path Data_pipeline/Data/Combined/variants/public25_japan_surface/combined/combined_environment.nc
```

## 输出布局

- 合成扩散（纯合成场；仅底图）：
  - `.../synthetic_latest/run_report.json`：运行与媒体清单。
  - `.../synthetic_latest/media/microplastic_diffusion_panel.png` + `.eps`
  - `.../synthetic_latest/media/microplastic_diffusion.gif`
- 数据集驱动扩散代理（多种子；使用真实 `uo/vo` + `land_mask`）：
  - `.../dataset_latest_suite/dataset_latest_suite_suite_manifest.json`：种子列表和输出索引。
  - `.../dataset_latest_suite/dataset_latest_suite_seed*_panel.png` + `.eps`
  - `.../dataset_latest_suite/dataset_latest_suite_seed*.gif`
- 数据集驱动多污染物叠加（微塑料 + 油 + 聚集/风化反应）：
  - `.../dataset_latest_multispecies/dataset_latest_multispecies_panel.png` + `.eps`
  - `.../dataset_latest_multispecies/dataset_latest_multispecies.gif`
  - `.../dataset_latest_multispecies/dataset_latest_multispecies_manifest.json`
  - 多种子套件：
    - `.../dataset_latest_multispecies_suite/dataset_latest_multispecies_suite_suite_manifest.json`
    - `.../dataset_latest_multispecies_suite/dataset_latest_multispecies_suite_seed*_panel.png` + `.eps`
    - `.../dataset_latest_multispecies_suite/dataset_latest_multispecies_suite_seed*.gif`
- 三维洋流（最终扩散式色图；方向着色箭头；多视角）：
  - `.../current_viz_final/*_diffusion_el*_az*.png` + `.eps`
