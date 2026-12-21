"""Check the elbow motion law and the nominal, upright insertion geometry."""
from math import isclose
import numpy as np

from check_descent import calculate, model_path, samples, SOLVER

BODIES = ("Screw_Custom_D56_H260", "Bearing_Custom_ID64_OD84")
CHANNELS = ["TIME"] + [f"Bodies/{b}/Pos_{j}" for b in BODIES
                       for j in ("TX", "TY", "TZ", "YAW", "PITCH", "ROLL")]


def elbow(k, times, q, delta):
    """J3, degrees. Derivatives at the two boundaries are one-sided limits."""
    t = np.linspace(times[k], times[k+1], 1001)
    duration = t[-1]-t[0]
    u = (t-t[0])/duration
    s = u*u*(3-2*u)
    ds, dds = 6*u*(1-u)/duration, (6-12*u)/duration**2
    dq, correction = np.degrees([q[k+1, 2]-q[k, 2], delta[k][2]])
    speeds, accelerations = [], []
    for d in (0., correction):
        factor = dq + 4*(1-2*s)*d
        speeds.append(factor*ds)
        accelerations.append(factor*dds - 8*d*ds**2)
        # Cross-check derivatives against the position law on the interior.
        angle = dq*s + 4*s*(1-s)*d
        fd = np.diff(angle, n=2)/(duration/1000)**2
        np.testing.assert_allclose(fd, accelerations[-1][1:-1], atol=.002, rtol=0)
    return t, np.array(speeds), np.array(accelerations)


def insertion(archived):
    data = np.array(list(samples(SOLVER.read_bytes(), CHANNELS, rows=901, columns=669)))
    rows = data[data[:, 0] >= 14.25]
    if np.max(np.abs(rows[:, [4, 5, 6, 10, 11, 12]])) > 1e-8:
        raise ValueError("Parallel vertical axes required for this section check")
    t = rows[:, 0]
    offset = np.linalg.norm(rows[:, 1:3]-rows[:, 7:9], axis=1)
    np.testing.assert_allclose(offset[t <= 16.05], archived[:, 10], atol=1e-8, rtol=0)
    # The last settled position and the screw base share the nominal table plane.
    top = rows[:, 3]+260/2
    below_top = top - rows[:, 9]
    if not isclose(rows[-1, 9]-(rows[-1, 3]-130), 5., abs_tol=.05):
        raise ValueError("Revisit the assumed half-width of the bearing")
    nominal = (64-56)/2
    return t, below_top, offset, nominal-offset


def main():
    rows, delta, _, _ = calculate()
    _, times, _, q = model_path()
    for k in (0, 1):
        t, v, a = elbow(k, times, q, delta)
        for unit, x in (("deg/s", v), ("deg/s^2", a)):
            peaks = np.max(np.abs(x), axis=1)
            print(f"J3 {t[0]:.2f}-{t[-1]:.2f} s: {peaks[0]:.4f} -> {peaks[1]:.4f} "
                  f"{unit} ({peaks[1]/peaks[0]-1:+.2%})")
    t, depth, offset, gap = insertion(rows)
    print(f"At peak offset, bearing centre is {-depth[offset.argmax()]:.4f} mm above top")
    for half in (0, 4, 5, 6):
        # Centre plane for half=0, otherwise a sensitivity case for ring width.
        selected = (depth >= -half) & (depth <= 260+half)
        first = np.flatnonzero(selected)[0]
        j = np.flatnonzero(selected)[gap[selected].argmin()]
        print(f"Half-width {half} mm, n={selected.sum()}, entry bracket {t[first-1]:.6f}.."
              f"{t[first]:.6f} s, min gap {gap[j]:.6f} mm at {t[j]:.6f} s, "
              f"offset {offset[j]:.6f} mm")
    for label, mask in (("approach", t <= 16.05), ("full guide", t >= 16.5)):
        print(f"{label}, n={mask.sum()}, projected gap {gap[mask].min():.6f}.."
              f"{gap[mask].max():.6f} mm")
    print(f"Final bearing centre above screw base: {260-depth[-1]:.5f} mm")


if __name__ == "__main__":
    main()
