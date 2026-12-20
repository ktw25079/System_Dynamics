"""Static shoulder load from the archived RMD mass properties and pick pose."""
import csv
from math import cos, sin, radians, isclose, pi
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PIVOTS = {1: 190, 2: 186, 3: 182, 4: 178, 5: 174, 6: 138}


def entity(model, kind, index):
    block = model.split(f"\n{kind} / {index}\n", 1)[1].split("!", 1)[0]
    return dict(line[2:].split(" = ", 1) for line in block.splitlines()
                if line.startswith(", ") and " = " in line)


def xyz(marker, field="QP"):
    return tuple(map(float, marker[field].split(",")))


def rotate(point, pivot, angle, vertical):
    """Rotate about initial +Z (J1/J5) or +Y in this model."""
    x, y, z = (a - b for a, b in zip(point, pivot))
    c, s = cos(angle), sin(angle)
    local = (x*c-y*s, x*s+y*c, z) if vertical else (x*c+z*s, y, z*c-x*s)
    return tuple(a + b for a, b in zip(local, pivot))


def static_loads(model, pose):
    # Use the frame after J1: yaw does not change vertical gravity.
    g = -float(model.split("KGRAV = ")[1].splitlines()[0]) / 1000
    pivots = {}
    for j, key in PIVOTS.items():
        marker = entity(model, "MARKER", key)
        frame = (0, 0, 0) if j in (1, 5) else (pi, pi/2, 0)
        if any(abs(a-b) > 1e-9 for a, b in zip(xyz(marker, "REULER"), frame)):
            raise ValueError(f"Check J{j} frame")
        pivots[j] = xyz(marker)
    angles = {j: radians(float(pose[f"J{j}_deg"])) for j in pivots}
    for part_id, distal in [(7, 2), (6, 3), (5, 4), (4, 5), (3, 6), (11, 6), (12, 0)]:
        part = entity(model, "PART", part_id)
        if any(xyz(part, "QG") + xyz(part, "REULER")):
            raise ValueError("The archived model uses coincident body frames")
        mass = float(part["MASS"])
        cm = entity(model, "MARKER", part["CM"])
        point = xyz(cm)
        if distal:
            for j in range(distal, 1, -1):
                point = rotate(point, pivots[j], angles[j], j == 5)
        else:
            # The stationary screw starts in world coordinates. Undo only the base yaw.
            point = rotate(point, pivots[1], -angles[1], True)
        arm_mm = pivots[2][0] - point[0]
        yield part["NAME"].strip("'"), mass, arm_mm, mass*g*arm_mm/1000


def report_payload(model):
    """Compare each tool + workpiece mass with the published UR3 rating."""
    # Manufacturer references and limits of this comparison: docs/torque_review.md
    rating_kg = 3.0
    by_name = {}
    for index in (11, 12, 14):
        part = entity(model, "PART", index)
        by_name[part["NAME"].strip("'")] = float(part["MASS"])
    tool = by_name["Gripper2F85_Rigid_Single"]
    # The screw and bearing are transported in separate operations.
    for label, workpiece in (("empty", 0.0), ("screw", by_name["Screw_Custom_D56_H260"]),
                             ("bearing", by_name["Bearing_Custom_ID64_OD84"])):
        total = tool + workpiece
        print(f"Model payload ({label}): {total:.4f} kg, "
              f"{total/rating_kg:.2f} x UR3 rating ({rating_kg:.1f} kg), "
              f"excess {total-rating_kg:.4f} kg")
        if workpiece > rating_kg:
            print(f"  Workpiece alone exceeds rating by {workpiece-rating_kg:.4f} kg")
        else:
            print(f"  Mass left for tooling: {rating_kg-workpiece:.4f} kg")


def read_table(filename):
    with (ROOT / filename).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def main():
    model = (ROOT / "model/SystemDynamics_UR3_pick_place_screw_bearing.rmd").read_text(
        encoding="utf-8-sig")
    poses = {r["name"]: r for r in read_table("data/joint_table.csv")}
    if any(poses["screw_pick"][f"J{j}_deg"] != poses["screw_hold"][f"J{j}_deg"]
           for j in PIVOTS):
        raise ValueError("The pick and hold poses must coincide")
    report_payload(model)
    loads = list(static_loads(model, poses["screw_hold"]))
    for name, mass, arm, moment in loads:
        print(f"{name:28s} {mass:.6f} kg  {arm:8.3f} mm  {moment:9.6f} N m")
    samples = [(float(r["time_s"]), float(r["axis_torque_Nm"]))
               for r in read_table("results/torque_timeseries.csv")
               if r["joint"] == "J2_Shoulder" and r["axis_component"] == "TZ"]
    # Exclude the constraint handover and both ends of the dwell.
    for start, end, parts, count in [(1.55, 1.65, loads[:-1], 5), (1.85, 1.95, loads, 4)]:
        predicted = sum(item[-1] for item in parts)
        measured = [v for t, v in samples if start < t < end]
        if len(measured) != count or not all(isclose(v, predicted, abs_tol=.001) for v in measured):
            raise ValueError(f"Check static equilibrium at {start}–{end} s")
        print(f"{start:.2f}–{end:.2f} s  calculated {predicted:.6f}  "
              f"solver mean {sum(measured)/len(measured):.6f} N m")
    print("PASS: static shoulder moments at nine stored instants")


if __name__ == "__main__":
    main()
