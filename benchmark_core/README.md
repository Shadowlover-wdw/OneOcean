# Benchmark Core（核心评测模块）

`benchmark_core` 是论文中使用的最终定量 benchmark，提供：

- 从 `combined_environment.nc` 注入数据驱动的洋流；
- 标准任务定义；
- 确定性的回合记录；
- 基于 `land_mask` 和地形深度的约束检查；
- 用于论文表格和消融实验的批量扫描工具。

## 导出 drift cache

```bash
python3 -m benchmark_core.cli.export_drift_cache \
  --nc Data_pipeline/Data/Combined/variants/scene/combined/combined_environment.nc \
  --u-var utotal \
  --v-var vtotal \
  --time-index 0 \
  --depth-index 0 \
  --out runs/benchmark_core/_cache/drift_scene_t0_d0.npz
```

## 单次运行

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

## 批量扫描

```bash
python3 -m benchmark_core.cli.run_matrix \
  --drift-npz runs/benchmark_core/_cache/drift_scene_t0_d0.npz \
  --preset paper_v1 \
  --dynamics-model 6dof \
  --constraint-mode hard \
  --bathy-mode hard \
  --validate
```

## 输出

`runs/benchmark_core/` 下每个运行根目录包含：

- `run_meta.json`
- `spec_snapshot.json`
- `metrics.json`
- `metrics.csv`
- `summary.csv`
- `results_manifest.json`
- `agents/agent_*/...` 记录器数据流

## 标准任务

- `go_to_goal_current`
- `station_keeping`
- `route_following_waypoints`
- `depth_profile_tracking`
- `formation_transit_multiagent`
- `fish_herding_8uuv`
- `pipeline_inspection_leak_detection`
- `area_scan_terrain_recon`
- `surface_pollution_cleanup_multiagent`
- `underwater_pollution_lift_5uuv`

## 扩展任务

- `spiral_motion`：螺旋升降任务。默认半径 2 m、爬升/下潜 2.5 m、2 圈、总时长 60 s；使用同一套 6DoF 动力学和航点成功判据。

```bash
python3 -m benchmark_core.cli.run \
  --drift-npz runs/_cache/pool_drift.npz \
  --task spiral_motion --difficulty easy --controller go_to_goal \
  --n-agents 1 --seed 0 --dynamics-model 6dof \
  --constraint-mode hard --bathy-mode off
```

## 说明

- 论文默认设置为 `--dynamics-model 6dof`。
- 约束执行是工程层面的真实性门槛，不是完整的流体动力学模型。
- `docs/MODEL_SCOPE.md` 说明了已实现的动力学和污染方程与配置字段、限制之间的对应关系。
- `HeadlessOceanEnv.step(actions_xyz=None)` 默认保留内置控制器，同时接受外部核心坐标系速度指令，供 ROS 2 等集成使用。
- `docs/LLM_PLANNER_DIAGNOSTICS.md` 将高层规划器的有效性、回退和成本与底层控制器性能分开分析。
- BC 训练工具位于 `benchmark_core/ml/`。
- 网页演示的回放导出可通过 `python3 -m benchmark_core.cli.export_demo_replay` 完成。
