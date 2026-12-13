# PollutionModel3D（重构后运行说明）

本模块提供 OCPNet 使用的三维欧拉污染输运模型。

## 主要变更

- 包导入改为相对导入，模块更安全。
- 修复了质量平衡报告中的运行时崩溃。
- 提供稳定 CLI：`OCPNet/pollution/cli.py`，可端到端执行。
- 从运行时路径中移除了旧的 notebook 导出脚本。

## 快速运行

在仓库根目录执行：

```bash
python -m OCPNet.pollution.cli run-synthetic --output-dir OCPNet/output/pollution_refactor/synthetic_run
```

命令会写出：

- `run_summary.json`
- `run_report.json`
- `.../media/` 下的扩散面板 PNG 和 GIF

## 数据集驱动的洋流可视化

```bash
python -m OCPNet.pollution.cli render-currents \
  --nc-path Data_pipeline/Data/Combined/combined_environment.nc \
  --output-dir OCPNet/output/pollution_refactor/current_viz
```

生成：

- `base_current_3d.png`
- `total_current_3d.png`

## 数据集驱动的扩散代理可视化

```bash
python -m OCPNet.pollution.cli run-dataset-driven \
  --nc-path Data_pipeline/Data/Combined/variants/scene/combined/combined_environment.nc \
  --output-dir OCPNet/output/pollution_refactor/dataset_diffusion
```

生成：

- `dataset_diffusion_panel.png`
- `dataset_diffusion.gif`

## NetCDF 统计摘要

```bash
python -m OCPNet.pollution.cli analyze-nc \
  --nc-path Data_pipeline/Data/Combined/combined_environment.nc
```
