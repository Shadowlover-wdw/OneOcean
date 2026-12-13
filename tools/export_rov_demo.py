#!/usr/bin/env python3
"""用 OneOcean 自己的 6DoF 仿真生成公版 BlueROV2 Heavy 网页回放数据。

该脚本只依赖 OneOcean 的 `benchmark_core`，不依赖任何外部 ROV 代码或模型。
它运行一次管线巡检或螺旋升降任务，记录位姿并写入网页回放 JSON。
"""
from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
TOOLS = Path(__file__).resolve().parent
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

from benchmark_core.controllers import preset_controller  # noqa: E402
from benchmark_core.env import EnvConfig, HeadlessOceanEnv  # noqa: E402
from benchmark_core.tasks import preset_task  # noqa: E402
from make_pool_drift_cache import build_pool_cache  # noqa: E402


def _core_pos_to_three(p) -> list[float]:
    # core: x=east, y=depth-down, z=north; Three: x=east, y=up, z=south
    return [float(p[0]), -float(p[1]), -float(p[2])]


def _core_quat_to_three(q) -> list[float]:
    # core (xyzw) -> Three y-up; 180-degree rotation about x: flip y/z.
    return [float(q[0]), -float(q[1]), -float(q[2]), float(q[3])]


def _ensure_cache(path: Path) -> None:
    if path.is_file():
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [sys.executable, str(TOOLS / "make_pool_drift_cache.py"), "--out", str(path)],
        check=True,
        cwd=str(ROOT),
    )


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", default="docs/demo/rov/run.json")
    ap.add_argument("--cache", default="runs/_cache/pool_drift.npz")
    ap.add_argument("--task", default="pipeline_inspection_leak_detection",
                    choices=["pipeline_inspection_leak_detection", "spiral_motion"])
    ap.add_argument("--difficulty", default="easy", choices=["easy", "medium", "hard"])
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args(argv)

    cache = Path(args.cache).expanduser()
    if not cache.is_absolute():
        cache = ROOT / cache
    _ensure_cache(cache)

    env_cfg = EnvConfig(
        drift_cache_npz=str(cache),
        pollution_model="gaussian",
        dt_s=1.0,
        dynamics_model="6dof",
        constraint_mode="hard",
        bathy_mode="off",
        tile_size_x_m=40.0,
        tile_size_z_m=40.0,
        rec_write_csv=False,
        rec_step_stride=1,
    )
    task = preset_task(args.task, args.difficulty)
    controller = preset_controller(
        "go_to_goal", max_speed_mps=float(env_cfg.max_speed_mps)
    )
    out_dir = ROOT / "runs" / "_cache" / "rov_demo_episode"
    env = HeadlessOceanEnv(env_cfg, out_dir=out_dir, seed=int(args.seed), n_agents=1)
    env.reset(task=task, controller=controller)

    trajectory: list[list[float]] = []
    quaternions: list[list[float]] = []
    done = False
    steps = 0
    while not done:
        done, info = env.step()
        obs = env.observe()
        trajectory.append(_core_pos_to_three(obs["positions_xyz"][0]))
        quaternions.append(_core_quat_to_three(obs["quaternions_xyzw"][0]))
        steps += 1

    route_core = getattr(env.task_state, "pipeline_xyz", None)
    if route_core is None:
        route_core = getattr(env.task_state, "waypoints_xyz", None)
    if route_core is None:
        route_core = np.asarray([obs["positions_xyz"][0]])
    route = [_core_pos_to_three(p) for p in np.asarray(route_core, dtype=float)]

    leaks_core = getattr(env.task_state, "leak_xyz", None)
    if leaks_core is None:
        leaks = []
    else:
        leaks = [_core_pos_to_three(p) for p in np.asarray(leaks_core, dtype=float)]

    meta = {
        "task": str(args.task),
        "controller": "go_to_goal（OneOcean 6DoF）",
        "seed": int(args.seed),
        "success": bool(info.get("success", False)),
        "failure": None if info.get("success") else "timeout",
        "steps": int(steps),
        "control_dt_s": float(env_cfg.dt_s),
        "time_to_success_s": (
            float(env.time_to_success_s)
            if env.time_to_success_s is not None
            else None
        ),
        "episode_return": None,
        "standoff_rmse_m": None,
        "min_standoff_m": None,
        "energy_proxy": float(env.energy_proxy),
        "constraint_violations": int(env.constraint_violations),
        "vehicle": "BlueROV2 Heavy（公版可视化）",
        "dynamics": "OneOcean benchmark_core 6DoF",
    }
    payload = {
        "schema": "oneocean.playback.v1",
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "meta": meta,
        "route": route,
        "pipeline_leaks": leaks,
        "trajectory": trajectory,
        "quaternions_xyzw": quaternions,
        "rocks": [],
        "seabed_y": -20.0,
    }
    env.close()

    out = Path(args.out).expanduser()
    if not out.is_absolute():
        out = ROOT / out
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=1), encoding="utf-8")
    print(json.dumps({
        "out": str(out),
        "success": meta["success"],
        "steps": meta["steps"],
        "time_to_success_s": meta["time_to_success_s"],
        "trajectory_points": len(trajectory),
        "route_points": len(route),
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
