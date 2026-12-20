"""Approximate J2 during screw lift from the six joint motions and lumped masses."""
from math import cos, sin, radians, dist, isclose
from static_shoulder import ROOT, PIVOTS, entity, xyz, rotate, read_table


def setup():
    model = (ROOT / "model/SystemDynamics_UR3_pick_place_screw_bearing.rmd").read_text(
        encoding="utf-8-sig")
    rows = {r["name"]: r for r in read_table("data/joint_table.csv")}
    hold, lift = rows["screw_hold"], rows["screw_lift"]
    start, end = float(hold["time_s"]), float(lift["time_s"])
    pivots = {j: xyz(entity(model, "MARKER", key)) for j, key in PIVOTS.items()}
    gravity = -float(model.split("KGRAV = ")[1].splitlines()[0]) / 1000
    grip = xyz(entity(model, "MARKER", 166))
    bodies = []
    for part_id, joint in [(7, 2), (6, 3), (5, 4), (4, 5), (3, 6), (11, 6), (12, 6)]:
        part = entity(model, "PART", part_id)
        cm = xyz(entity(model, "MARKER", part["CM"]))
        if part_id == 12:
            # The screw centre and its attachment coincide. Joint 18 couples it to marker 166.
            attach = entity(model, "ELEMENTARY_JOINT", 18)
            if (attach["I"], attach["J"], attach["DOF"]) != ("207", "166", "111000"):
                raise ValueError("Unexpected screw constraint")
            if dist(cm, xyz(entity(model, "MARKER", 207))) > 1e-6:
                raise ValueError("Screw CM is offset from the grasp")
            cm = grip
        bodies.append((joint, cm, float(part["MASS"])))

    def angles(t):
        # Cubic interpolation with zero endpoint velocities for this lift only.
        u = (t - start) / (end - start)
        if not 0 <= u <= 1:
            raise ValueError("Time outside the lift")
        blend = u*u*(3 - 2*u)
        return {j: radians((1-blend)*float(hold[f"J{j}_deg"]) + blend*float(lift[f"J{j}_deg"]))
                for j in pivots}

    def transform(point, last, q):
        for j in range(last, 0, -1):
            point = rotate(point, pivots[j], q[j], j in (1, 5))
        return point

    def positions(t):
        q = angles(t)
        return [transform(cm, joint, q) for joint, cm, _ in bodies]

    def moments(t, h):
        before, current, after = positions(t-h), positions(t), positions(t+h)
        yaw = angles(t)[1]
        origin = transform(pivots[2], 1, angles(t))
        # J2 is +Y in the frame after J1. Differentiate in the fixed world frame.
        def along_x(v):
            return v[0]*cos(yaw) + v[1]*sin(yaw)

        weight, motion = 0., 0.
        for p0, p, p1, (_, _, mass) in zip(before, current, after, bodies):
            a = [(x0-2*x+x1)/(1000*h*h) for x0, x, x1 in zip(p0, p, p1)]
            r = [(x-y)/1000 for x, y in zip(p, origin)]
            weight -= mass * along_x(r) * gravity
            motion += mass * (r[2]*along_x(a) - along_x(r)*a[2])
        return weight, motion

    for t, row in [(start, hold), (end, lift)]:
        ref = tuple(float(row[f"grip_marker_{axis}"]) for axis in "xyz")
        if dist(positions(t)[-1], ref) > 1e-5:
            raise ValueError("Grasp position differs from joint_table.csv")
    return start, end, moments


def compare_lift():
    """Return the last pre-lift sample and a common time grid for both models."""
    start, end, moments = setup()
    joint = [(float(r["time_s"]), float(r["axis_torque_Nm"]))
             for r in read_table("results/torque_timeseries.csv")
             if r["joint"] == "J2_Shoulder" and r["axis_component"] == "TZ"]
    if len(joint) != 901 or any(b[0] <= a[0] for a, b in zip(joint, joint[1:])):
        raise ValueError("Expected 901 ordered J2 samples")
    baseline = max((t, v) for t, v in joint if t < start)
    rows = []
    for t, solver in joint:
        if not start < t < end:
            continue
        weight, motion = moments(t, 0.0001)
        if not isclose(weight + motion, sum(moments(t, 0.00005)), abs_tol=1e-5):
            raise ValueError("Unstable numerical differentiation")
        rows.append((t, solver, weight, motion))
    if len(rows) != 51 or rows[0][:2] != max(joint, key=lambda p: abs(p[1])):
        raise ValueError("Check archived lift interval and peak timing")
    return baseline, rows


def main():
    (t0, hold), rows = compare_lift()
    errors = []
    for t, solver, weight, motion in rows:
        estimate = weight + motion
        errors.append(abs(estimate - solver))
        print(f"{t:.3f} s  gravity {weight:.4f}  motion {motion:.4f}  "
              f"estimate {estimate:.4f}  solver {solver:.4f} N m")

    t1, peak = rows[0][:2]
    rise = peak - hold
    if rise <= 0 or errors[0] != max(errors):
        raise ValueError("Unexpected J2 rise or time of maximum difference")
    # This rise is the change in solver output, not an isolated inertia term.
    print(f"{t0:.3f} to {t1:.3f} s: solver rise {rise:.4f} N m")
    print(f"First difference / peak: {100*errors[0]/abs(peak):.2f}%  "
          f"first difference / rise: {100*errors[0]/rise:.2f}%")
    print(f"{len(rows)} samples: mean absolute difference {sum(errors)/len(errors):.4f}, "
          f"maximum {max(errors):.4f} N m")


if __name__ == "__main__":
    main()
