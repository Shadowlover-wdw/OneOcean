# OceanGym Benchmark — 场景来源与许可说明

本 track 使用 **HoloOcean 2.0.1** 打包的 Unreal 世界作为基础“外部水下场景”。

## 当前运行方式（Linux，打包世界）

- HoloOcean 客户端：`holoocean==2.0.1`
- 打包的 Ocean 世界安装在：
  - `~/.local/share/holoocean/2.0.1/worlds/Ocean/`
- benchmark 运行使用的场景示例：
  - `PierHarbor-HoveringCamera`
  - `OpenWater-HoveringCamera`
  - `Dam-HoveringCamera`
  - `SimpleUnderwater-Hovering`

我们渲染两种视角：
- **第三人称**：`ViewportCapture`
- **第一人称**：`LeftCamera`

## 外部来源

工作区缓存（不提交到 git）：
- `runs/_cache/external_scenes/oceangym/`
  - `OceanGym_small.zip`
  - `OceanGym_large_v2.zip`
  - `HoloOcean2.zip`

依赖说明中提到的上游参考：
- `OceanGPT/OceanGym`（benchmark/框架参考）

## 大型包状态（OceanGym_large_v2.zip）

`OceanGym_large_v2.zip` 包含一个 **Unreal Engine 项目**（EngineAssociation `5.3`）以及 Win64 编辑器产物，
并且**不包含** Linux 打包的 `*.pak` 世界。

在当前 Linux 环境中，不能直接把 HoloOcean 运行时“切换”到这个大型包，除非：
- 在具备 UE 构建能力的机器上从 UE5.3 构建/烘焙打包世界，然后
- 将生成的世界包安装到 HoloOcean 的 worlds 目录。

目前，benchmark 输出使用已安装的打包 Ocean 世界（见上）。

## 为使其成为“我们的”版本所做的修改

代码修改位于：
- `oneocean(iros-2026-code)/tracks/oceangym_benchmark/`

主要修改：
- 记录策略（相机/轨道/追逐）以确保水下媒体清晰；
- 任务实现 + 指标 + 清单；
- 数据接地钩子：从 `combined_environment.nc` 导出的洋流（NPZ）用于漂移/平流。

## 资源清单（打包 Ocean 世界中存在的内容）

打包 Ocean 世界附带大量 Unreal 资源。为快速检查“是否存在”，我们扫描：
- `~/.local/share/holoocean/2.0.1/worlds/Ocean/Linux/Manifest_UFSFiles_Linux.txt`

确认存在的资源示例（按清单路径）：
- **船舶/小艇（水面）**：
  - `Holodeck/Content/Worlds/ContainerShips/*`（集装箱船网格/材质/纹理）
  - `Holodeck/Content/Worlds/Boats/*` 和 `Holodeck/Content/Worlds/BoatPack/*`（多种小艇和道具）
  - `Holodeck/Content/HolodeckContent/Agents/SurfaceVessel/*`（水面艇智能体 BP/网格）
- **管道（结构/道具）**：
  - `Holodeck/Content/Worlds/DamEnvironment/Meshes/*Pipe*`
  - `Holodeck/Content/Worlds/ModularHarborSet/Meshes/*Pipe*`
- **飞行器（智能体）**：
  - `Holodeck/Content/HolodeckContent/Agents/FixedWing/*`（FixedWing / Archer 飞机几何）

按名称未找到的内容（清单字符串扫描）：
- 明确的 `oil*`、`platform*`、`rig*` 命名世界资源（唯一命中的 “oil” 子串无关：`Sm_Toiliet`）。

## 再分发/合规说明（待 Lane F 最终确认）

HoloOcean / Unreal 派生资源通常有再分发限制（与 Epic UE EULA 相关）。
除非明确确认，我们将所有外部二进制/资源视为**不可再分发**。

本仓库只包含我们的**脚本**和**元数据**；大型第三方二进制/资源保留在本地缓存中。
