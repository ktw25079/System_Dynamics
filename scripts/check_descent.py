"""Reconstruct the UR3 descent from the archived model and Plot. No solver run."""
import argparse
import csv
from math import dist

import numpy as np

from read_plot import samples
from static_shoulder import ROOT, PIVOTS, entity, read_table, rotate, xyz

RESULT = ROOT / "results/descent.csv"
SOLVER = ROOT / "results/solver/UR3_v81_clean_optimized.rplt"
JOINTS = ("Base", "Shoulder", "Elbow", "Wrist1", "Wrist2", "Wrist3")
COLUMNS = ["TIME", *(f"Bodies/{body}/Pos_T{axis}" for body in
           ("Bearing_Custom_ID64_OD84", "Screw_Custom_D56_H260") for axis in "XYZ"),
           *(f"Expression/EX_MOTION_Rev_J{i}_{name}/Value" for i, name in enumerate(JOINTS, 1)),
           "Expression/EX_GRIP_BEARING_TO_TCP/Value", "Expression/EX_GUIDE_BEARING_VERTICAL_DROP/Value"]
HEADER = ("time_s", "bearing_x_mm", "bearing_y_mm", "bearing_z_mm", "screw_x_mm",
          "screw_y_mm", "screw_z_mm", "grip_x_mm", "grip_y_mm", "grip_z_mm",
          "bearing_to_screw_xy_mm", "grip_to_target_xy_mm", "trial_grip_to_target_xy_mm")


def model_path():
    model = (ROOT / "model/SystemDynamics_UR3_pick_place_screw_bearing.rmd").read_text(
        encoding="utf-8-sig")
    pivots = [xyz(entity(model, "MARKER", k)) for k in PIVOTS.values()]
    point = xyz(entity(model, "MARKER", 170))
    if point != xyz(entity(model, "MARKER", 166)):
        raise ValueError("Check the two grip reference markers")

    def position(q):
        p = point
        for j in range(5, -1, -1):
            p = rotate(p, pivots[j], q[j], j in (0, 4))
        return np.array(p)

    poses = read_table("data/joint_table.csv")
    for r in poses:
        angles = np.radians([float(r[f"J{j}_deg"]) for j in range(1, 7)])
        if dist(position(angles), [float(r[f"grip_marker_{k}"]) for k in "xyz"]) > 1e-5:
            raise ValueError("Frame reconstruction failed")
    # The two descent segments use simultaneous cubic STEP displacements.
    selected = [r for r in poses if r["name"] in
                ("bearing_over_screw", "bearing_align_screw", "bearing_insert")]
    times = [float(r["time_s"]) for r in selected]
    targets = np.array([[float(r[f"target_{k}"]) for k in "xyz"] for r in selected])
    q = np.radians([[float(r[f"J{j}_deg"]) for j in range(1, 7)] for r in selected])
    if times != [14.25, 15.05, 16.05] or not np.all(targets[:, :2] == [-250, -245]):
        raise ValueError("Unexpected descent waypoints")
    for j in range(6):
        expr = model.split(f"\nMOTION / {2*j+1}\n")[1].split("\\")[0].replace("\n", "")
        for k in (0, 1):
            key = f"STEP(Time,{times[k]:.3f},0,{times[k+1]:.3f},("
            step = float(expr.split(key)[1].split(")")[0])
            if abs(np.radians(step) - (q[k+1, j]-q[k, j])) > 1e-8:
                raise ValueError("Joint table differs from motion definition")
    return position, times, targets, q


def midpoint_adjustment(position, mid, target):
    """Solve only J1..3 at the midpoint, leaving wrist angles unchanged."""
    adjusted = mid.copy()
    for _ in range(8):
        residual = target - position(adjusted)
        if np.linalg.norm(residual) < 1e-7:
            return adjusted - mid
        h = 1e-6
        jac = np.column_stack([(position(adjusted+v)-position(adjusted-v))/(2*h)
                               for v in np.eye(6)[:3]*h])
        adjusted[:3] += np.linalg.solve(jac, residual)
    raise ValueError("Midpoint correction did not converge")


def calculate():
    position, times, targets, q = model_path()
    delta = [midpoint_adjustment(position, (q[k]+q[k+1])/2, (targets[k]+targets[k+1])/2)
             for k in (0, 1)]

    def path(t):
        k = int(t > times[1])
        u = (t-times[k])/(times[k+1]-times[k])
        s = u*u*(3-2*u)
        original = (1-s)*q[k]+s*q[k+1]
        return original, original + 4*s*(1-s)*delta[k]

    plot = np.array(list(samples(SOLVER.read_bytes(), COLUMNS, rows=901, columns=669)))
    if not np.all(np.diff(plot[:, 0]) > 0) or not np.allclose(plot[[0, -1], 0], [0, 18.5]):
        raise ValueError("Invalid Plot time grid")
    guided = plot[plot[:, 0] >= 16.5]
    if (len(guided) == 0 or not np.all(guided[:, -1] == 1)
            or np.ptp(guided[:, 1:3], axis=0).max() > 1e-6
            or not np.allclose(np.linalg.norm(guided[:, 1:3]-guided[:, 4:6], axis=1), .35, atol=.005)):
        raise ValueError("Check the guide after release")
    rows = []
    for t, bx, by, bz, sx, sy, sz, *rest in plot:
        if not times[0] <= t <= times[-1]:
            continue
        original, trial = path(t)
        if max(abs(original-rest[:6])) > 1e-7 or rest[-2:] != [1, 0]:
            raise ValueError("Check saved motion and grip/guide channels")
        grip = position(rest[:6])
        rows.append([t, bx, by, bz, sx, sy, sz, *grip, dist((bx, by), (sx, sy)),
                     dist(grip[:2], targets[0, :2]), dist(position(trial)[:2], targets[0, :2])])
    if len(rows) != 87:
        raise ValueError("Expected 87 stored samples")
    rows = np.array(rows)
    offsets = np.linalg.norm(rows[:, 1:4]-rows[:, 7:10], axis=1)
    if not np.allclose(offsets, 0.350755, atol=1e-5, rtol=0):
        raise ValueError("Check bearing and finger reference points")
    return rows, delta, path, position


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="regenerate the 87-row CSV")
    args = parser.parse_args()
    rows, delta, path, position = calculate()
    if args.write:
        with RESULT.open("w", newline="", encoding="utf-8") as out:
            writer = csv.writer(out, lineterminator="\n")
            writer.writerow(HEADER)
            writer.writerows([[f"{v:.9f}" for v in row] for row in rows])
    with RESULT.open(encoding="utf-8") as src:
        reader = csv.reader(src)
        if tuple(next(reader)) != HEADER:
            raise ValueError("Unexpected CSV header")
        saved = np.array(list(reader), dtype=float)
    if saved.shape != rows.shape or not np.allclose(rows, saved, rtol=0, atol=1e-8):
        raise ValueError("CSV differs from the archived run")
    for label, group in [("first", rows[rows[:, 0] <= 15.05]), ("second", rows[rows[:, 0] > 15.05])]:
        peak = group[group[:, 10].argmax()]
        print(f"{label}: {len(group)} samples, centre distance {peak[10]:.6f} mm at {peak[0]:.6f} s")
        print(f"  grip vs target: original {max(group[:,11]):.6f}, trial {max(group[:,12]):.6f} mm")
    print("Midpoint adjustments in degrees (J1 to J3):", np.degrees(delta)[:, :3])
    for t in (14.25, 14.65, 15.05, 15.55, 16.05):
        p = position(path(t)[0])
        print(f"{t:.2f} s: grip vs target {dist(p[:2], (-250, -245)):.6f} mm")
    print("Bearing to grip (3D):", dist(rows[0, 1:4], rows[0, 7:10]), "mm")
    for start, end in ((14.25, 15.05), (15.05, 16.05)):
        times = np.linspace(start, end, 1001)
        for idx, label in enumerate(("original", "trial")):
            angles = np.array([path(t)[idx] for t in times])
            points = np.array([position(q) for q in angles])
            speed = np.degrees(np.gradient(angles[:, 2], times))
            if np.any(np.diff(points[:, 2]) > 0):
                raise ValueError("Nonmonotone descent")
            peak = np.max(np.linalg.norm(points[:, :2] + [250, 245], axis=1))
            print(f"{start:.2f} s {label}: grid peak {peak:.5f} mm, J3 {max(abs(speed)):.3f} deg/s")


if __name__ == "__main__":
    main()
