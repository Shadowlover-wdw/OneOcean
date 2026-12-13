from __future__ import annotations

import numpy as np

from benchmark_core.tasks import (
    CANONICAL_TASKS_10,
    EXTRA_TASKS,
    compute_success,
    preset_task,
    reset_task,
)


def test_spiral_task_is_an_extra_not_a_canonical_task():
    assert "spiral_motion" in EXTRA_TASKS
    assert "spiral_motion" not in CANONICAL_TASKS_10
    assert len(CANONICAL_TASKS_10) == 10


def test_spiral_waypoints_form_a_closed_helix():
    cfg = preset_task("spiral_motion", "easy")
    lo = np.array([0.0, 2.0, 0.0])
    hi = np.array([40.0, 18.0, 40.0])
    state = reset_task(np.random.default_rng(0), (lo, hi), cfg, n_agents=1)
    wps = np.asarray(state.waypoints_xyz)
    assert wps.shape == (36, 3)
    np.testing.assert_allclose(wps[0], wps[-1], atol=1e-6)
    assert wps[:, 1].min() < wps[:, 1].max()
    # The horizontal projection stays on a radius-2 circle around the centre.
    xy = wps[:, [0, 2]]
    center = 0.5 * (lo[[0, 2]] + hi[[0, 2]])
    radius = np.linalg.norm(xy - center, axis=1)
    np.testing.assert_allclose(radius, 2.0, atol=0.2)


def test_spiral_success_is_reaching_the_final_waypoint():
    cfg = preset_task("spiral_motion", "easy")
    lo = np.array([0.0, 2.0, 0.0])
    hi = np.array([40.0, 18.0, 40.0])
    state = reset_task(np.random.default_rng(0), (lo, hi), cfg, n_agents=1)
    state.waypoint_index = len(state.waypoints_xyz) - 1
    state.goal_xyz = state.waypoints_xyz[-1].copy()
    pos = state.waypoints_xyz[-1][None, :]
    ok, info = compute_success(
        cfg,
        step_index=100,
        dt_s=1.0,
        positions_xyz=pos,
        task_state=state,
        pollution_source_xyz=None,
        pollution_total_mass=None,
    )
    assert ok
    assert info["waypoints_total"] == 36
