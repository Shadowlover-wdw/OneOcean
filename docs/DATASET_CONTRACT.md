# OneOcean 环境数据集约定

本文档定义 OneOcean benchmark 接受的数据集格式。校验器接受一小组别名，报告解析后的映射，并报告缺失的单位和掩码定义。

## 标准模式

| 项目 | 必需 | 标准名称 | 接受的别名 | 维度 | 单位/含义 |
|---|---:|---|---|---|---|
| 纬度 | 是 | `latitude` | `lat` | `latitude` | `degrees_north`，严格递增 |
| 经度 | 是 | `longitude` | `lon` | `longitude` | `degrees_east`，严格递增 |
| 时间 | 否 | `time` | -- | `time` | CF 兼容的时间坐标 |
| 深度 | 否 | `depth` | -- | `depth` | 米，向下为正 |
| 东向流 | 是 | 选定变量对 | `utotal`、`uo`、`water_u` 或 `u` | 通常为 `time × depth × latitude × longitude` | m/s，向东为正 |
| 北向流 | 是 | 选定变量对 | `vtotal`、`vo`、`water_v` 或 `v` | 同东向流 | m/s，向北为正 |
| 地形 | 是 | `elevation` | `bathymetry`、`terrain_elevation` | `latitude × longitude` | 相对海面的米数，向上为正 |
| 有效性掩码 | 是 | `land_mask` | `invalid_mask`、`mask` | `latitude × longitude` | 0 表示有效水域；1 表示无效地形、陆地或 NoData |

洋流变量对按以下顺序解析：`utotal/vtotal`、`uo/vo`、`water_u/water_v`，最后是 `u/v`。如果产品使用不同名称，或不希望使用自动优先级，请使用 `--u-var` 和 `--v-var`。潮汐分量（`utide/vtide`）、盐度（`so`）、温度（`thetao`）、海面高度（`zos`）和污染场均为可选。

`land_mask` 记录地形有效性，包括越界和 NoData 单元。合并步骤会将无效的 `elevation` 单元存为零。使用方必须应用该掩码来排除这些存储占位值。

单深度产品包含随时间变化的二维洋流快照。`tiny` 产品使用近表层。`scene` 和 `public` 产品保留 Copernicus Marine 返回的实际深度层。启用潮汐的产品会使用配置的衰减剖面将表层潮汐分量扩展到不同深度。

## 坐标与仿真坐标系

NetCDF 洋流分量是东向/北向。OneOcean 的核心坐标系为 `[x, y, z] = [东, 深度向下, 北]`，单位米。经度映射到局部 `x`，纬度映射到局部 `z`，局部地理原点为 `(latitude_min, longitude_min)`。因此洋流变量对映射为 `[u, 0, v]`。ROS 使用 ENU，因此可选桥接会将核心 `[x, y, z]` 映射到 ROS `[x, z, -y]`。

## 数据来源记录

发布产品应在适用时记录：

- 源数据集和产品标识；
- 请求的和实际的区域、时间区间和深度层；
- 是否包含潮汐，以及潮汐如何对齐和进行深度剖面化；
- 坐标修复、插值、外推和缺失值处理；
- 生成时间和软件/环境版本。

新产品应在 NetCDF 属性中使用可移植的源文件名，并在 `variant.json` 中使用相对路径。

## 校验产品

从 `requirements.txt` 安装数据管线依赖，然后运行：

```bash
python3 tools/validate_environment_product.py \
  Data_pipeline/Data/Combined/variants/scene/combined/combined_environment.nc \
  --json-out runs/validation/scene.json
```

退出码为 `0` 表示 `PASS` 或 `PASS_WITH_WARNINGS`，`2` 表示 `FAIL`。默认情况下，缺失单位和来源信息会产生警告。使用 `--strict-units` 可让不符合预期的单位导致校验失败。

对于自定义变量对：

```bash
python3 tools/validate_environment_product.py custom_environment.nc \
  --u-var east_velocity --v-var north_velocity \
  --strict-units --json-out runs/validation/custom.json
```

完整的 JSON 报告包含维度、标准映射、采样数值范围、NaN/Inf 比例、坐标单调性、变量属性和机器可读的问题代码。

## NetCDF 到 benchmark 的往返校验

标准发布文件使用洋流维度 `time × depth × latitude × longitude`。导出一个固定切片并与 NetCDF 源进行比较：

```bash
python3 -m benchmark_core.cli.export_drift_cache \
  --nc Data_pipeline/Data/Combined/variants/scene/combined/combined_environment.nc \
  --u-var utotal --v-var vtotal --time-index 0 --depth-index 0 \
  --out runs/benchmark_core/_cache/drift_scene_t0_d0.npz

python3 tools/validate_environment_product.py \
  Data_pipeline/Data/Combined/variants/scene/combined/combined_environment.nc \
  --u-var utotal --v-var vtotal \
  --drift-npz runs/benchmark_core/_cache/drift_scene_t0_d0.npz \
  --time-index 0 --depth-index 0
```

往返校验要求纬度/经度数组完全一致，并默认以绝对容差 `1e-6` 比较两个洋流分量。

## 标准变体

当前生成的发布集为：

| 变体 | 区域和时段 | 深度 | 网格/时间 | 合并 NetCDF | 完整变体目录 | 用途 |
|---|---|---|---:|---:|---|
| `tiny` | 42.1–42.7 N，71.2–70.2 W；2025 | 请求 0–1 m；返回一层，约 0.494 m | 62 × 101；357 个时间步 | 28.97 MB | 约 45 MB | 测试、演示、浏览器资源 |
| `scene` | 32–33 N，66.5–65.5 W；2025 年 12 月 | 0–200 m；26 层 | 240 × 240；23 个时间步 | 689.88 MB | 约 660 MiB | 高分辨率仿真场景接地 |
| `public` | 30–40 N，72–62 W；2025 | 0–200 m；26 层 | 41 × 41；357 个时间步 | 175.37 MB | 约 1.2 GiB | 大范围公开分发 |

NetCDF 列报告合并文件大小；目录列包含源子集、地形裁剪、元数据和派生资源。在此约定之前生成的现有产品会通过校验，但会给出有说明的属性警告；重新生成会写入缺失的单位和掩码语义。

## 运行经过校验的回合

导出缓存后，使用常规 benchmark CLI 并要求运行校验：

```bash
python3 -m benchmark_core.cli.run \
  --drift-npz runs/benchmark_core/_cache/drift_scene_t0_d0.npz \
  --task go_to_goal_current --difficulty medium --controller go_to_goal \
  --pollution-model gaussian --n-agents 1 --seed 0 \
  --dynamics-model 6dof --constraint-mode hard --bathy-mode hard --validate
```
