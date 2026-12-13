# 数据与管线优化日志

本文件是海洋数据管线输出“改了什么、为什么改、如何复现”的唯一事实来源。

## 日志位置
- 工作区副本：`DATA_PIPELINE_LOG.md`
- 代码仓库副本（纳入版本控制）：`oneocean(iros-2026-code)/DATA_PIPELINE_LOG.md`

## 2026-02-21/22 — 多深度修复 + bbox 正确性 + 新组合输出

### 目标（为什么要改动）
- 我们需要一条可靠的管线来生成 `combined_environment.nc`，适用于：
  - 机器人仿真场景/任务构建（需要真实的三维海洋场，而不是单一表层），
  - 实验可复现性，
  - 以及最终多尺度的公开数据集发布。

### 发现的根因（哪里坏了）
1) **原始请求配置下只返回单深度**：
   - 在当时的请求配置（dataset_id/bbox/time/vars/client 版本）下，数据集
     `cmems_mod_glo_phy_anfc_0.083deg_PT1H-m` 只返回**一个**深度坐标：
     - `depth=[0.49402499198913574]`（米）
   - 证据（来自 `tools/test_cmems_depths.py`，2026-02-22）：
     - `range depth values: [0.49402499198913574]`
     - `single depth values: [0.49402499198913574]`
   - 后果：基于该源构建的任何“三维”环境实际上退化为 2.5D（单深度）。

2) **历史 bbox 缺陷：经纬度被交换**，产生了科学上错误的水体数据集：
   - 旧的 `Data_pipeline/Data/GOPAF/combined_gopaf_data.nc` 包含：
     - 纬度约 `[-66, -65]`
     - 经度约 `[32, 33]`
   - 但目标区域（地形裁剪和管线默认值使用的）是：
     - 纬度 `[32, 33]`，经度 `[-66.5, -65.5]`
   - 后果：管线可能生成一个“干净”的组合文件，但实际上是**错误位置的水体场叠加到目标地形区域**。

### 实施的修复（如何纠正）
1) **切换到多深度 CMEMS 产品用于基础物理 + 洋流**
   - 选择的数据集（多深度、多变量）：`cmems_mod_glo_phy_my_0.083deg_P1D-m`
     - 使用变量：`so`、`thetao`、`uo`、`vo`、`zos`
     - 确认多深度（例如测试区域在约 0.494–186 m 内有 26 个深度层）

2) **加入严格的 bbox 校验，防止“静默错误”输出**
   - 水体子集文件会针对请求的 bbox 进行校验。
   - 如果看起来被交换（经度范围与请求纬度重叠，反之亦然），管线会快速失败。

3) **移除交互式登录依赖**
   - `copernicusmarine.login()` 可能提示覆盖凭证文件。
   - 管线现在将凭证直接传给 `copernicusmarine.subset()`，避免阻塞。
   - 凭证仍来自环境变量：
     - `COPERNICUSMARINE_USERNAME`
     - `COPERNICUSMARINE_PASSWORD`

4) **成功重新生成新的组合数据集**
   - 输出：`Data_pipeline/Data/Combined/combined_environment.nc`
   - 关键属性（场景质量默认值）：
     - 维度：`time=30`、`depth=26`、`latitude=240`、`longitude=240`
     - 变量：`so`、`thetao`、`uo`、`vo`、`zos`、`elevation`、`land_mask`
     - 启用严格坐标检查（防止 bbox 不匹配）
   - 注意：`land_mask` 标记地形裁剪存在 NaN 的像素（陆地/越界）；这些像素的 elevation 填充为 `0.0`。

### 当前输出（现在该用哪些）
- 标准（默认）组合：
  - `Data_pipeline/Data/Combined/combined_environment.nc`（多深度，默认不含潮汐）
- 标准组合使用的（默认）水体子集：
  - `Data_pipeline/Data/GOPAF/combined_gopaf_data.nc`
- 多尺度变体：
  - `Data_pipeline/Data/Combined/variants/tiny/combined/combined_environment.nc`
  - `Data_pipeline/Data/Combined/variants/scene/combined/combined_environment.nc`
  - `Data_pipeline/Data/Combined/variants/public/combined/combined_environment.nc`

### 论文/实验说明（引用或描述时）
- “单深度”问题不是插值缺陷，而是之前使用的 CMEMS 数据集选择本身的属性。
- bbox 交换缺陷是正确性问题，如果未发现可能使结论失效。
- 我们现在生成多深度 `uo/vo` 场，使仿真中可以实现随深度变化的流动。
- CMEMS 再分析产品中剩余的 NaN 在写入水体子集前按**插补/平滑**处理：
  - 先在经纬度上做 3×3 滑动平均，再沿经/纬度对边缘和角点做最近邻填充。

### 复现命令（安全；不打印凭证）
- 校验旧数据集的深度行为：
  - 激活环境后：`python tools/test_cmems_depths.py`
- 获取正确的多深度水体子集：
  - 运行 `Data_pipeline/run_pipeline.py`（默认值已更新）
- 生成 tiny/scene/public 变体：
  - 激活环境后：`python Data_pipeline/generate_variants.py --which tiny,scene,public --overwrite`

### 一键生成与复用
- 标准（默认）一键：
  - `python Data_pipeline/run_pipeline.py --overwrite`
- 标准复用（跳过重新获取）：
  - `python Data_pipeline/run_pipeline.py --skip-water-fetch --water-file Data_pipeline/Data/GOPAF/combined_gopaf_data.nc --overwrite`
- 变体一键：
  - `python Data_pipeline/generate_variants.py --which tiny,scene,public --overwrite`
- 变体复用（若各变体目录已有缓存文件，则跳过重新裁剪/获取）：
  - `python Data_pipeline/generate_variants.py --which tiny,scene,public --overwrite --reuse-existing`

### 深度回退说明（逐深度堆叠）
- 如果基础数据集深度范围请求只返回一层，管线可回退为请求一组深度并堆叠。
- 风险/缓解：
  - 请求单深度时，CMEMS 可能返回**最近可用**的深度层（不是精确请求值）。
  - 使用该模式时，我们会在生成的水体文件属性中同时记录**请求深度列表**和**实际返回深度值**。

---

## 2026-02-21/22 — 变体 + 潮汐 + 粗网格公开发布

### 潮汐决策（做什么以及为什么）
- 我们为 **tiny** 和 **scene** 变体包含潮汐（短时间窗，下载量可控）。
- 对于 **public** 变体，目前默认**排除**潮汐：
  - 潮汐产品是逐小时的，多年跨度会大幅增加下载量；
  - public 变体面向“易于下载”（粗空间网格 + 月度时间）。
- 实现细节：
  - 潮汐数据集（`cmems_mod_glo_phy_anfc_merged-uv_PT1H-i`）仅表层（`depth=1`），因此我们将其广播到所有深度，并对齐到基础数据集时间网格。
  - 限制：时间对齐使用**最近采样**到基础数据集 `time` 网格（日/月）。这是为体量/速度做的工程权衡，**不适合**需要真实高频潮汐周期的仿真。
  - 限制：将潮汐广播到所有深度是强工程近似，**不保证**物理准确的三维潮汐结构。

### 潮汐垂向剖面升级（深度模型）
- 我们加入了可选的轻量潮汐深度模型，用于潮汐数据仅表层且必须广播的情况：
  - `broadcast`：随深度恒定（旧行为）
  - `exp_decay`：乘以 `exp(-(z-z0)/tide_z0_m)`（随深度的工程衰减）
  - `linear`：乘以 `max(0, 1-(z-z0)/tide_zmax_m)`
- 当前变体默认值（2026-02-22）：
  - `tiny`：`exp_decay`，`tide_z0_m=30m`
  - `scene`：`exp_decay`，`tide_z0_m=50m`
  - `public`：潮汐关闭

### 变体参数（当前默认值）
- `tiny`：
  - bbox：纬度 `[32.40, 32.60]`，经度 `[-66.20, -66.00]`
  - 时间：`2024-06-01 .. 2024-06-03`（日）
  - 深度：`0 .. 50m`
  - dataset_id：`cmems_mod_glo_phy_my_0.083deg_P1D-m`
  - 潮汐：启用
- `scene`：
  - bbox：纬度 `[32.0, 33.0]`，经度 `[-66.5, -65.5]`
  - 时间：`2024-06-01 .. 2024-06-30`（日）
  - 深度：`0 .. 200m`
  - dataset_id：`cmems_mod_glo_phy_my_0.083deg_P1D-m`
  - 潮汐：启用
- `public`：
  - bbox：纬度 `[30.0, 40.0]`，经度 `[-72.0, -62.0]`
  - 时间：`2021-01-01 .. 2024-12-01`（月；受数据集可用性约束）
  - 深度：`0 .. 200m`
  - dataset_id：`cmems_mod_glo_phy_my_0.083deg_P1M-m`
  - 潮汐：关闭
  - 组合网格：`target_res_deg=0.25`

### 多变体输出（各用于什么）
- `tiny`：快速迭代/调试（小 bbox + 短时间 + 浅深度）
- `scene`：场景/任务构建（高分辨率地形网格 + 多深度 + 日时间 + 可选潮汐）
- `public`：可发布（更大 bbox + 多年月度 + 0.25° 粗网格；不含潮汐）

### 输出网格与掩码
- `Combine.interpolate_and_merge_fast` 现在支持：
  - `target_res_deg` 对地形/输出网格降采样（用于 `public`）
  - `land_mask`（uint8）标记地形裁剪存在 NaN 的位置（通常为陆地/越界）
  - elevation 的 NaN 填充为 0.0，原始 NaN 位置保留在 `land_mask` 中

### 变体文件写入位置
- `Data_pipeline/Data/Combined/variants/<variant>/combined/combined_environment.nc`
- 每个变体目录还包含：
  - `terrain/filtered_data.tif`
  - `water/combined_gopaf_data.nc`
  - `variant.json`（参数 + 来源）

### 清理/归档
- 校验后删除了过时产物（错误 bbox 水体文件、无效组合输出、一次性中间下载、`.DS_Store`、缓存）。
- 不需要各变体的中间子集文件；每个变体只保留 `water/combined_gopaf_data.nc`。
- 删除了各变体下旧的 `combined_environment.nc.bak.*` 备份，避免浪费磁盘并混淆“最新”选择。

### 磁盘占用快照（截至 2026-02-22）
- 标准组合文件：`Data_pipeline/Data/Combined/combined_environment.nc` ≈ 331 MiB
- `tiny` 变体目录：`Data_pipeline/Data/Combined/variants/tiny` ≈ 2 MiB（组合文件 ≈ 1.7 MiB）
- `scene` 变体目录：`Data_pipeline/Data/Combined/variants/scene` ≈ 572 MiB（组合文件 ≈ 569 MiB）
- `public` 变体目录：`Data_pipeline/Data/Combined/variants/public` ≈ 183 MiB（组合文件 ≈ 22 MiB）

### 环境快照（截至 2026-02-22）
- python：3.13.11
- copernicusmarine：2.3.0
- xarray：2026.2.0
- netCDF4：1.7.4
- rasterio：1.5.0

### 再分发/许可说明（公开发布）
- CMEMS/Copernicus 数据可能有再分发限制。公开发布前应确认我们：
  - 是否只按允许条款发布**派生**产品（例如我们的 `combined_environment.nc`），和/或
  - 发布**脚本 + 参数**（附从 CMEMS 获取的说明），而不是再分发原始子集。
