#!/usr/bin/env python3
"""生成一个用于网页演示的 40 m 水池 drift cache。

该缓存只包含公开的合成环境数据：规则经纬度网格、东/北向洋流、海床地形和
有效性掩码。它不依赖 Copernicus 凭证，也不包含任何 ROV 模型数据。
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import numpy as np

_METERS_PER_DEG_LAT = 111_132.0


def build_pool_cache(
    out_npz: str | Path,
    *,
    half_size_m: float = 20.0,
    resolution_m: float = 1.0,
    depth_m: float = 20.0,
    east_mps: float = 0.14,
    north_mps: float = 0.0,
) -> dict:
    out = Path(out_npz).expanduser().resolve()
    out.parent.mkdir(parents=True, exist_ok=True)

    n = int(round(2.0 * float(half_size_m) / float(resolution_m))) + 1
    x = np.linspace(-float(half_size_m), float(half_size_m), n)
    z = np.linspace(-float(half_size_m), float(half_size_m), n)
    xx, zz = np.meshgrid(x, z)

    lat = z / _METERS_PER_DEG_LAT
    lon = x / _METERS_PER_DEG_LAT

    # 轻微空间变化，避免整张流场是常数。
    ripple = 0.02 * np.sin(2.0 * math.pi * xx / 16.0) * np.cos(2.0 * math.pi * zz / 16.0)
    u = float(east_mps) + ripple
    v = float(north_mps) + ripple * 0.5
    elevation = -float(depth_m) + 0.15 * np.sin(2.0 * math.pi * xx / 8.0) * np.cos(
        2.0 * math.pi * zz / 8.0
    )
    elevation = np.minimum(elevation, 0.0)
    land_mask = np.zeros_like(elevation, dtype=np.float64)

    np.savez_compressed(
        out,
        latitude=lat,
        longitude=lon,
        u=u.astype(np.float64),
        v=v.astype(np.float64),
        elevation=elevation.astype(np.float64),
        land_mask=land_mask,
    )
    meta = {
        "schema": "oneocean.pool_drift.v1",
        "out_npz": str(out),
        "grid": {"n_lat": int(lat.size), "n_lon": int(lon.size)},
        "current": {
            "east_mean_mps": float(np.mean(u)),
            "north_mean_mps": float(np.mean(v)),
        },
        "bathymetry": {
            "elevation_min_m": float(np.min(elevation)),
            "elevation_max_m": float(np.max(elevation)),
        },
    }
    out.with_suffix(".json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    return meta


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", default="runs/_cache/pool_drift.npz")
    ap.add_argument("--half-size-m", type=float, default=20.0)
    ap.add_argument("--resolution-m", type=float, default=1.0)
    ap.add_argument("--depth-m", type=float, default=20.0)
    ap.add_argument("--east-mps", type=float, default=0.14)
    ap.add_argument("--north-mps", type=float, default=0.0)
    args = ap.parse_args()
    meta = build_pool_cache(
        args.out,
        half_size_m=args.half_size_m,
        resolution_m=args.resolution_m,
        depth_m=args.depth_m,
        east_mps=args.east_mps,
        north_mps=args.north_mps,
    )
    print(json.dumps(meta, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
