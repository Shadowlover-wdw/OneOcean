# 数据管线

本目录是项目使用的标准海洋环境数据管线。它从地形和海洋物理数据源构建 `combined_environment.nc`，再导出面向论文的数据集变体。

## 范围

- `GeoTIFF_Data.py`：裁剪并预处理 GEBCO 地形数据
- `GOPAF_Data.py`：获取并组装 CMEMS 海洋变量
- `Combine.py`：将地形和水体场对齐到同一网格
- `run_pipeline.py`：端到端生成标准组合数据集
- `generate_variants.py`：生成 `tiny`、`scene` 和 `public` 发布变体

## 输出

主要输出写入 `Data/`：

- `Data/Combined/combined_environment.nc`：标准合并环境数据集
- `Data/Combined/variants/tiny/combined/combined_environment.nc`：最小的调试/网页变体
- `Data/Combined/variants/scene/combined/combined_environment.nc`：保真度更高的场景构建变体
- `Data/Combined/variants/public/combined/combined_environment.nc`：更轻量的公开分发变体

详细生成日志、设计决策和体量汇总记录在 `../DATA_PIPELINE_LOG.md`。
公开变量、坐标、单位、掩码和来源要求定义在 `../docs/DATASET_CONTRACT.md`。

## 快速开始

生成标准组合数据集：

```bash
python3 Data_pipeline/run_pipeline.py --overwrite
```

生成标准论文变体：

```bash
python3 Data_pipeline/generate_variants.py --which tiny,scene,public --overwrite
```

复用已有下载，只重新生成派生输出：

```bash
python3 Data_pipeline/generate_variants.py --which tiny,scene,public --overwrite --reuse-existing
```

## 依赖

- `COPERNICUSMARINE_USERNAME`
- `COPERNICUSMARINE_PASSWORD`
- `Data/` 下可用的 GEBCO GeoTIFF 瓦片

## 数据集模式

`combined_environment.nc` 中的核心变量：

- `elevation`：`latitude × longitude` 网格上的水深/地形
- `land_mask`：无效地形掩码；应作为有效性掩码使用，而不是字面上的陆地标签
- `so`、`thetao`、`uo`、`vo`：`time × depth × latitude × longitude` 上的水体变量
- `zos`：`time × latitude × longitude` 上的海面高度场

可选的潮汐变体还会包含：

- `utide`、`vtide`
- `utotal`、`vtotal`

校验生成的产品并写出机器可读报告：

```bash
python3 tools/validate_environment_product.py \
  Data_pipeline/Data/Combined/variants/scene/combined/combined_environment.nc \
  --json-out runs/validation/scene.json
```

## 说明

- `scene` 是用于仿真器场景接地的主要数据集。
- `public` 是更轻量的分发目标。
- `tiny` 主要用于正确性检查、演示和面向浏览器的资源。
- 深度处理、潮汐对齐和发布策略决策记录在 `../DATA_PIPELINE_LOG.md`。
