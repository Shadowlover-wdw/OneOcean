# ROS 2 集成

`oneocean_ros` 是围绕公开 `HeadlessOceanEnv` 接口的可选 ROS 2 Jazzy 桥接。它是集成层，不是额外的仿真后端；数据管线和 benchmark core 不依赖 ROS 包。

## 坐标与接口约定

- OneOcean 核心坐标系：`[x, y, z] = [东, 深度向下, 北]`，单位米。
- ROS map 坐标系：ENU `[x, y, z] = [东, 北, 上]`。
- 向量转换：`core [x, y, z] -> ROS [x, z, -y]`。
- `/cmd_vel` 线速度按 ENU 解释，并转换到核心坐标系。
- 外部指令与内置控制器经过相同的速度裁剪、动力学、洋流、地形约束、记录器、任务更新和成功判定逻辑。
- 设置 `control_mode:=internal` 可在仍然发布 ROS 观测的同时运行配置的 OneOcean 控制器。

## 话题与服务

针对每个从 0 开始的智能体索引发布：

- `/oneocean/agents/agent_<id>/odom`（`nav_msgs/Odometry`）
- `/oneocean/agents/agent_<id>/current`（`geometry_msgs/Vector3Stamped`）
- `/oneocean/agents/agent_<id>/pollution`（`std_msgs/Float32`）
- `/oneocean/agents/agent_<id>/bathymetry`（`std_msgs/Float32`，正数表示水深；被掩码/未知单元为 NaN）

桥接还发布 `/clock` 和 `/oneocean/episode/metrics`（JSON 格式的 `std_msgs/String`）。它订阅 `/oneocean/agents/agent_<id>/cmd_vel`，其中 ID 补零（例如 `agent_000`）。`/oneocean/reset`、`/oneocean/step` 和 `/oneocean/get_task_state` 使用 `std_srvs/Trigger`；JSON 状态在响应消息中返回。当 `autostart:=false` 时，步进服务很有用。默认情况下，复位会保留配置的种子；设置 `increment_seed_on_reset:=true` 可随回合索引推进种子。

## 在 Ubuntu 24.04 / ROS 2 Jazzy 上构建

先安装常规 OneOcean Python 依赖。ROS 不在 `requirements.txt` 中。

```bash
source /opt/ros/jazzy/setup.bash
export ONEOCEAN_ROOT=/path/to/OneOcean
export PYTHONPATH="$ONEOCEAN_ROOT:$PYTHONPATH"

mkdir -p ~/oneocean_ros_ws/src
ln -s "$ONEOCEAN_ROOT/integrations/ros2/oneocean_ros" ~/oneocean_ros_ws/src/oneocean_ros
cd ~/oneocean_ros_ws
colcon build --symlink-install
source install/setup.bash
```

按照 `docs/DATASET_CONTRACT.md` 导出 drift cache，然后启动：

```bash
ros2 launch oneocean_ros oneocean_core.launch.py \
  drift_npz:=/absolute/path/to/drift_scene_t0_d0.npz
```

手动步进：

```bash
ros2 run oneocean_ros oneocean_bridge --ros-args \
  -p drift_npz:=/absolute/path/to/drift_scene_t0_d0.npz \
  -p autostart:=false
ros2 service call /oneocean/step std_srvs/srv/Trigger '{}'
```

论文发布使用的主机没有系统级安装 ROS，因此仓库回归测试覆盖外部动作边界、坐标转换、观测转换、裁剪和向后兼容性，而不把 ROS 作为核心依赖。该包还在 `osrf/ros:jazzy-desktop` 容器中完成构建和启动：话题发现和 `/oneocean/step` 服务调用均成功完成。
