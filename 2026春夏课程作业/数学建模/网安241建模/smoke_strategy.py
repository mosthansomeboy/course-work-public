import argparse
import math
import os
from dataclasses import dataclass

import numpy as np
import pandas as pd
from scipy.optimize import differential_evolution


G = 9.8
MISSILE_SPEED = 300.0
SMOKE_RADIUS = 10.0
SMOKE_VALID_SECONDS = 20.0
SMOKE_SINK_SPEED = 3.0

FAKE_TARGET = np.array([0.0, 0.0, 0.0])
TRUE_TARGET_BOTTOM = np.array([0.0, 200.0, 0.0])
TRUE_TARGET_RADIUS = 7.0
TRUE_TARGET_HEIGHT = 10.0

MISSILES = {
    "M1": np.array([20000.0, 0.0, 2000.0]),
    "M2": np.array([19000.0, 600.0, 2100.0]),
    "M3": np.array([18000.0, -600.0, 1900.0]),
}

UAVS = {
    "FY1": np.array([17800.0, 0.0, 1800.0]),
    "FY2": np.array([12000.0, 1400.0, 1400.0]),
    "FY3": np.array([6000.0, -3000.0, 700.0]),
    "FY4": np.array([11000.0, 2000.0, 1800.0]),
    "FY5": np.array([13000.0, -2000.0, 1300.0]),
}


@dataclass
class SmokePlan:
    uav: str
    missile: str
    heading_deg: float
    speed: float
    release_time: float
    fuse_delay: float

    @property
    def burst_time(self):
        return self.release_time + self.fuse_delay


def unit(v):
    n = np.linalg.norm(v)
    if n == 0:
        return v
    return v / n


MISSILE_DIRS = {name: unit(FAKE_TARGET - pos) for name, pos in MISSILES.items()}
MISSILE_HIT_TIMES = {
    name: np.linalg.norm(pos - FAKE_TARGET) / MISSILE_SPEED
    for name, pos in MISSILES.items()
}


def target_sample_points(n_angle=12):
    points = [TRUE_TARGET_BOTTOM, TRUE_TARGET_BOTTOM + np.array([0.0, 0.0, TRUE_TARGET_HEIGHT])]
    for z in [0.0, TRUE_TARGET_HEIGHT, TRUE_TARGET_HEIGHT / 2.0]:
        for i in range(n_angle):
            a = 2.0 * math.pi * i / n_angle
            points.append(
                TRUE_TARGET_BOTTOM
                + np.array([TRUE_TARGET_RADIUS * math.cos(a), TRUE_TARGET_RADIUS * math.sin(a), z])
            )
    return np.array(points)


FULL_TARGET_POINTS = target_sample_points()
# 默认采用真目标几何中心作为遮蔽判定点。若要做更保守的圆柱整体验证，
# 可把下面一行改为 TARGET_POINTS = FULL_TARGET_POINTS。
TARGET_POINTS = np.array([[0.0, 200.0, TRUE_TARGET_HEIGHT / 2.0]])


def missile_position(missile, t):
    return MISSILES[missile] + MISSILE_SPEED * t * MISSILE_DIRS[missile]


def heading_vector_xy(heading_deg):
    a = math.radians(heading_deg)
    return np.array([math.cos(a), math.sin(a), 0.0])


def smoke_burst_point(plan):
    p0 = UAVS[plan.uav]
    v = plan.speed * heading_vector_xy(plan.heading_deg)
    release = p0 + v * plan.release_time
    fall = np.array([0.0, 0.0, -0.5 * G * plan.fuse_delay ** 2])
    return release + v * plan.fuse_delay + fall


def smoke_center(plan, t):
    burst = smoke_burst_point(plan)
    return burst + np.array([0.0, 0.0, -SMOKE_SINK_SPEED * (t - plan.burst_time)])


def point_to_segment_distance(point, seg_a, seg_b):
    ab = seg_b - seg_a
    ap = point - seg_a
    denom = np.dot(ab, ab)
    if denom <= 1e-12:
        return np.linalg.norm(point - seg_a)
    lam = np.dot(ap, ab) / denom
    lam = min(1.0, max(0.0, lam))
    closest = seg_a + lam * ab
    return np.linalg.norm(point - closest)


def cloud_blocks_target_sample(missile, cloud, t, target_points=TARGET_POINTS):
    mpos = missile_position(missile, t)
    for p in target_points:
        if point_to_segment_distance(cloud, mpos, p) > SMOKE_RADIUS:
            return False
    return True


def is_shielded(missile, plans, t, target_points=TARGET_POINTS):
    for plan in plans:
        if plan.missile != missile:
            continue
        if t < plan.burst_time or t > plan.burst_time + SMOKE_VALID_SECONDS:
            continue
        if cloud_blocks_target_sample(missile, smoke_center(plan, t), t, target_points):
            return True
    return False


def effective_intervals(missile, plans, dt=0.05, target_points=TARGET_POINTS):
    end = MISSILE_HIT_TIMES[missile]
    ts = np.arange(0.0, end + dt, dt)
    flags = np.array([is_shielded(missile, plans, t, target_points) for t in ts], dtype=bool)
    intervals = []
    start = None
    for i, ok in enumerate(flags):
        if ok and start is None:
            start = ts[i]
        if start is not None and ((not ok) or i == len(flags) - 1):
            stop = ts[i - 1] if not ok else ts[i]
            intervals.append((float(start), float(stop + dt)))
            start = None
    total = float(flags.sum() * dt)
    return total, intervals


def total_effective_time(plans, missiles=None, dt=0.1):
    if missiles is None:
        missiles = sorted(set(p.missile for p in plans))
    return sum(effective_intervals(m, plans, dt=dt)[0] for m in missiles)


def cloud_cover_margin(missile, cloud, t, target_points=TARGET_POINTS):
    mpos = missile_position(missile, t)
    worst = 0.0
    for p in target_points:
        worst = max(worst, point_to_segment_distance(cloud, mpos, p))
    return SMOKE_RADIUS - worst


def smooth_shield_score(plans, missiles=None, dt=0.2):
    if missiles is None:
        missiles = sorted(set(p.missile for p in plans))
    score = 0.0
    for missile in missiles:
        end = MISSILE_HIT_TIMES[missile]
        ts = np.arange(0.0, end + dt, dt)
        for t in ts:
            best = -200.0
            for plan in plans:
                if plan.missile != missile:
                    continue
                if t < plan.burst_time or t > plan.burst_time + SMOKE_VALID_SECONDS:
                    continue
                best = max(best, cloud_cover_margin(missile, smoke_center(plan, t), t))
            if best > -200.0:
                score += 1.0 / (1.0 + math.exp(-best / 6.0)) * dt
    return score


def optimization_score(plans, missiles, dt):
    effective = total_effective_time(plans, missiles, dt=dt)
    return effective + 0.25 * smooth_shield_score(plans, missiles, dt=max(0.18, dt))


def plan_row(plan):
    burst = smoke_burst_point(plan)
    release = UAVS[plan.uav] + plan.speed * heading_vector_xy(plan.heading_deg) * plan.release_time
    total, intervals = effective_intervals(plan.missile, [plan], dt=0.02)
    return {
        "无人机编号": plan.uav,
        "干扰导弹": plan.missile,
        "飞行方向_度": plan.heading_deg,
        "飞行速度_m_s": plan.speed,
        "投放时间_s": plan.release_time,
        "引信延时_s": plan.fuse_delay,
        "投放点x": release[0],
        "投放点y": release[1],
        "投放点z": release[2],
        "起爆时间_s": plan.burst_time,
        "起爆点x": burst[0],
        "起爆点y": burst[1],
        "起爆点z": burst[2],
        "单弹有效遮蔽时长_s": total,
        "单弹有效区间": "; ".join(["%.2f-%.2f" % x for x in intervals]),
    }


def write_result(path, plans, missiles=None):
    rows = [plan_row(p) for p in plans]
    df = pd.DataFrame(rows)
    if missiles is None:
        missiles = sorted(set(p.missile for p in plans))
    summary_rows = []
    for m in missiles:
        total, intervals = effective_intervals(m, plans, dt=0.02)
        summary_rows.append({
            "导弹": m,
            "总有效遮蔽时长_s": total,
            "有效区间": "; ".join(["%.2f-%.2f" % x for x in intervals]),
        })
    summary = pd.DataFrame(summary_rows)
    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="strategy")
        summary.to_excel(writer, index=False, sheet_name="summary")


def objective_single(x, uav="FY1", missile="M1", bombs=1, dt=0.12):
    heading, speed = x[0], x[1]
    plans = []
    idx = 2
    release_times = []
    for i in range(bombs):
        release = x[idx]
        delay = x[idx + 1]
        idx += 2
        release_times.append(release)
        plans.append(SmokePlan(uav, missile, heading, speed, release, delay))
    release_times = sorted(release_times)
    penalty = 0.0
    for a, b in zip(release_times[:-1], release_times[1:]):
        if b - a < 1.0:
            penalty += 100.0 * (1.0 - (b - a))
    return -(optimization_score(plans, [missile], dt=dt) - penalty)


def solve_single_bomb(maxiter, popsize):
    bounds = [(160.0, 200.0), (70.0, 140.0), (0.0, 20.0), (0.1, 12.0)]
    res = differential_evolution(
        lambda x: objective_single(x, "FY1", "M1", 1, dt=0.10),
        bounds,
        maxiter=maxiter,
        popsize=popsize,
        polish=True,
        seed=2025,
        tol=0.01,
    )
    x = res.x
    return [SmokePlan("FY1", "M1", x[0], x[1], x[2], x[3])], res


def solve_single_pair(uav, missile, maxiter, popsize, seed=2030):
    bounds = [(0.0, 360.0), (70.0, 140.0), (0.0, 45.0), (0.1, 14.0)]
    res = differential_evolution(
        lambda x: objective_single(x, uav, missile, 1, dt=0.12),
        bounds,
        maxiter=maxiter,
        popsize=popsize,
        polish=True,
        seed=seed,
        tol=0.01,
    )
    x = res.x
    return [SmokePlan(uav, missile, x[0], x[1], x[2], x[3])], res


def solve_three_bombs(maxiter, popsize):
    bounds = [(160.0, 200.0), (70.0, 140.0)]
    for _ in range(3):
        bounds += [(0.0, 30.0), (0.1, 12.0)]
    res = differential_evolution(
        lambda x: objective_single(x, "FY1", "M1", 3, dt=0.12),
        bounds,
        maxiter=maxiter,
        popsize=popsize,
        polish=True,
        seed=2026,
        tol=0.01,
    )
    x = res.x
    plans = [SmokePlan("FY1", "M1", x[0], x[1], x[2 + 2 * i], x[3 + 2 * i]) for i in range(3)]
    plans.sort(key=lambda p: p.release_time)
    return plans, res


def objective_three_uavs(x, dt=0.12):
    uavs = ["FY1", "FY2", "FY3"]
    plans = []
    for i, u in enumerate(uavs):
        base = 4 * i
        plans.append(SmokePlan(u, "M1", x[base], x[base + 1], x[base + 2], x[base + 3]))
    return -optimization_score(plans, ["M1"], dt=dt)


def solve_three_uavs(maxiter, popsize):
    bounds = []
    for _ in range(3):
        bounds += [(0.0, 360.0), (70.0, 140.0), (0.0, 35.0), (0.1, 14.0)]
    res = differential_evolution(
        lambda x: objective_three_uavs(x, dt=0.12),
        bounds,
        maxiter=maxiter,
        popsize=popsize,
        polish=True,
        seed=2027,
        tol=0.01,
    )
    plans = []
    for i, u in enumerate(["FY1", "FY2", "FY3"]):
        base = 4 * i
        plans.append(SmokePlan(u, "M1", res.x[base], res.x[base + 1], res.x[base + 2], res.x[base + 3]))
    return plans, res


def objective_five_uavs(x, dt=0.16):
    plans = []
    missiles = ["M1", "M2", "M3"]
    for i, u in enumerate(["FY1", "FY2", "FY3", "FY4", "FY5"]):
        base = 5 * i
        missile = missiles[int(round(x[base + 4]))]
        plans.append(SmokePlan(u, missile, x[base], x[base + 1], x[base + 2], x[base + 3]))
    return -optimization_score(plans, missiles, dt=dt)


def solve_five_uavs(maxiter, popsize):
    bounds = []
    for _ in range(5):
        bounds += [(0.0, 360.0), (70.0, 140.0), (0.0, 45.0), (0.1, 14.0), (0.0, 2.0)]
    res = differential_evolution(
        lambda x: objective_five_uavs(x, dt=0.16),
        bounds,
        maxiter=maxiter,
        popsize=popsize,
        polish=False,
        seed=2028,
        tol=0.01,
    )
    plans = []
    missiles = ["M1", "M2", "M3"]
    for i, u in enumerate(["FY1", "FY2", "FY3", "FY4", "FY5"]):
        base = 5 * i
        missile = missiles[int(round(res.x[base + 4]))]
        plans.append(SmokePlan(u, missile, res.x[base], res.x[base + 1], res.x[base + 2], res.x[base + 3]))
    return plans, res


def problem1():
    plan = SmokePlan("FY1", "M1", 180.0, 120.0, 1.5, 3.6)
    total, intervals = effective_intervals("M1", [plan], dt=0.01)
    return [plan], total, intervals


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["fast", "better"], default="fast")
    parser.add_argument("--outdir", default=os.path.dirname(os.path.abspath(__file__)))
    args = parser.parse_args()

    if args.mode == "fast":
        maxiter, popsize = 12, 8
    else:
        maxiter, popsize = 55, 12

    os.makedirs(args.outdir, exist_ok=True)

    p1, total1, intervals1 = problem1()
    write_result(os.path.join(args.outdir, "problem1.xlsx"), p1, ["M1"])
    print("问题1: 有效遮蔽 %.3f s, 区间 %s" % (total1, intervals1))

    p2, r2 = solve_single_bomb(maxiter, popsize)
    write_result(os.path.join(args.outdir, "problem2.xlsx"), p2, ["M1"])
    print("问题2: 有效遮蔽 %.3f s" % total_effective_time(p2, ["M1"], dt=0.02))

    p3, r3 = solve_three_bombs(maxiter, popsize)
    write_result(os.path.join(args.outdir, "result1.xlsx"), p3, ["M1"])
    print("问题3: 有效遮蔽 %.3f s, 已保存 result1.xlsx" % total_effective_time(p3, ["M1"], dt=0.02))

    p4, r4 = solve_three_uavs(maxiter, popsize)
    write_result(os.path.join(args.outdir, "result2.xlsx"), p4, ["M1"])
    print("问题4: 有效遮蔽 %.3f s, 已保存 result2.xlsx" % total_effective_time(p4, ["M1"], dt=0.02))

    p5_m2, _ = solve_single_pair("FY4", "M2", max(8, maxiter // 2), max(5, popsize // 2), seed=2029)
    p5_m3, _ = solve_single_pair("FY5", "M3", max(8, maxiter // 2), max(5, popsize // 2), seed=2030)
    p5 = list(p4) + p5_m2 + p5_m3
    write_result(os.path.join(args.outdir, "result3.xlsx"), p5, ["M1", "M2", "M3"])
    print("问题5: 有效遮蔽 %.3f s, 已保存 result3.xlsx" % total_effective_time(p5, ["M1", "M2", "M3"], dt=0.02))


if __name__ == "__main__":
    main()
