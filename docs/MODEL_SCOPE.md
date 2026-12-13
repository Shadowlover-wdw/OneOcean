# 动力学与污染模型范围

本文档说明 benchmark 的动力学、污染模型及其配置字段。

## 核心坐标系与洋流耦合

核心状态使用世界位置 `p = [x, y, z] = [东, 深度向下, 北]`。数据集洋流为 `c = [u, 0, v]`。3DoF/6DoF 模式维护机体相对速度

`nu = [u_b, v_b, w_b, p_b, q_b, r_b]`。

对于对角质量 `M`、阻尼 `D` 和跟踪增益，实现的更新为

`tau_linear = Kp_linear (nu_cmd_linear - nu_linear)`

`tau_angular = Kp_angular (nu_cmd_angular - nu_angular) - Kd_angular nu_angular`

`M nu_dot = tau - D nu`

`p_dot = R(roll, yaw, pitch) nu_linear + c(p, t)`。

`nu_cmd_linear` 是转换到机体系的期望世界相对速度。角指令使偏航与水平运动对齐，并稳定 roll/pitch。积分使用配置的 `dt_s`；线速度、角速率、深度、倾角、瓦片边界、地形有效性和离底间隙由共享约束路径裁剪或拒绝。

该模型省略了辨识的附加质量、科里奥利项、恢复力、推进器分配、执行器延迟、作用在艇体上的波浪以及双向流体耦合。洋流作为外部采样的输运速度进入。

## 动力学模式

| 模式 | 状态更新 | 用途 |
|---|---|---|
| `kinematic` | 直接积分期望相对速度加洋流 | 快速调试和接口约定检查 |
| `3dof` | 使用对角速度模型但抑制 roll/pitch；保留平移和偏航 | 稳定的平面姿态消融 |
| `6dof` | 积分三个相对线速度和三个角速率，并限制姿态 | 默认 6DoF 模型 |

名称 `6dof` 指六分量机体速度和位姿更新。

## 默认动力学参数

| `EnvConfig` 字段 | 默认值 | 含义 |
|---|---:|---|
| `dt_s` | `1.0` | 外层仿真步长，秒 |
| `max_speed_mps` | `1.2` | 相对线速度上限 |
| `dyn_mass_linear` | `(12, 12, 12)` | 对角线性惯性近似 |
| `dyn_mass_angular` | `(6, 6, 6)` | 对角角惯性近似 |
| `dyn_damping_linear` | `(8, 8, 8)` | 对角线性阻尼 |
| `dyn_damping_angular` | `(3, 3, 3)` | 对角角阻尼 |
| `dyn_kp_linear` | `(18, 18, 18)` | 线速度跟踪增益 |
| `dyn_kp_angular` | `(10, 10, 10)` | 角速度跟踪增益 |
| `dyn_kd_angular` | `(2, 2, 2)` | 角速度阻尼增益 |
| `dyn_max_angular_rate_rps` | `(1.2, 1.2, 1.2)` | 角速率上限，rad/s |
| `dyn_yaw_rate_kp` | `2.0` | 偏航误差到期望偏航角速率的增益 |
| `dyn_attitude_rate_kp` | `2.0` | roll/pitch 稳定增益 |
| `dyn_max_tilt_rad` | `0.6` | roll/pitch 安全限制 |

所有字段都会序列化到 `run_meta.json` 和 `spec_snapshot.json`。可以通过构造 `EnvConfig` 覆盖它们；benchmark CLI 参数暴露模式以及环境级洋流/约束设置。

## 污染观测

每个智能体接收一个标量探测值

`o_i^c(t) = C(p_i(t), t)`。

合成场提供受控的任务信号，并根据记录的种子重新生成。

### 解析高斯场

轻量场为

`C(p,t) = m(t) C_peak exp(-||p - mu(t)||^2 / (2 sigma^2))`，

其中 `sigma_m=35`、`C_peak=1`，中心 `mu(t)` 由采样得到的水平洋流平流。对于内部连续围控任务，位于默认 35 m 汇半径内的智能体会施加

`m(t + dt) = m(t) max(0, 1 - 0.12 dt)`。

报告的 `mass_fraction` 为 `m(t)/m(0)`。

### OCPNet 3D 场

基于 OCPNet 的选项通过数值方法推进带有移动点源和局部智能体汇项的平流—扩散—反应式浓度场。其 benchmark 包装使用：

| `OCPNetConfig` 字段 | 默认值 |
|---|---:|
| `grid_resolution` | `(28, 28, 10)` |
| `time_step_s` | `2.0` |
| `diffusion_coefficient` | `8e-8` |
| `decay_rate` | `0.0` |
| `emission_rate` | `0.02` |
| `sink_radius_m` | `8.0` |
| `sink_strength_per_s` | `0.15` |

水平数据集洋流会被重采样并在模型深度上重复，垂向洋流为零。汇项会将配置的智能体邻域内单元乘以 `max(0, 1 - sink_strength_per_s × time_step_s)`。

## 污染任务定义

- `pollution_localization` 评估到隐藏浓度源的距离。
- `pollution_containment_multiagent` 是一个内部连续场任务，使用汇驱动的剩余质量。
- 水面污染清理（SPC），`surface_pollution_cleanup_multiagent`，衡量已完成离散污染源的比例。被分配的智能体必须在任务半径内保持 `cleanup_dwell_s`，之后该污染源标记为完成。中等难度使用 12 个污染源、8 s 停留和 1 台必需智能体；困难难度使用 6 个污染源、6 s 停留和 2 台必需智能体。
- 水下污染提升（UPL），`underwater_pollution_lift_5uuv`，使用五台智能体将载荷提升到水面阈值。四台智能体吸附并保持初始提升；第五台加入后，团队将载荷向上搬运。
