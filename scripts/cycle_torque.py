"""Torque statistics for one recorded UR3 cycle, without rerunning the solver."""
import argparse
import csv
from pathlib import Path
from math import isclose, isfinite, sqrt
from itertools import pairwise

ROOT = Path(__file__).resolve().parents[1]


def summarize(data):
    """Trapezoidal integral of squared output torque using recorded timestamps."""
    if len(data) < 2 or not all(isfinite(v) for row in data for v in row):
        raise ValueError("Missing or non-finite sample")
    integral = 0.0
    for (t0, a), (t1, b) in pairwise(data):
        if t1 <= t0:
            raise ValueError("Timestamps must increase")
        integral += (a*a + b*b) * 0.5 * (t1-t0)
    peak = max(range(len(data)), key=lambda i: abs(data[i][1]))
    rms = sqrt(integral / (data[-1][0] - data[0][0]))
    return peak, rms


def analyze():
    grouped = {}
    with (ROOT / "results/torque_timeseries.csv").open(encoding="utf-8-sig") as src:
        for row in csv.DictReader(src):
            if row["axis_component"] != "TZ":
                raise ValueError("Expected local TZ")
            grouped.setdefault(row["joint"], []).append(
                (float(row["time_s"]), float(row["axis_torque_Nm"])))
    with (ROOT / "results/motor_capacity_summary.csv").open(encoding="utf-8-sig") as src:
        reference = {row["joint"]: row for row in csv.DictReader(src)}
    if len(grouped) != 6 or grouped.keys() != reference.keys():
        raise ValueError("Expected the six archived joints")
    for joint in sorted(grouped):
        data = grouped[joint]
        if len(data) != 901 or abs(data[0][0]) > 1e-6 or abs(data[-1][0]-18.5) > 1e-6:
            raise ValueError(f"{joint}: expected 901 timestamps from 0 to 18.5 s")
        peak, rms = summarize(data)
        t, torque = data[peak]
        if not (isclose(t, float(reference[joint]["peak_time_s"]), abs_tol=1e-8)
                and isclose(abs(torque), float(reference[joint]["required_peak_abs_torque_Nm"]))):
            raise ValueError(f"{joint}: mismatch with archived peak")
        yield joint, data, peak, rms


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare to saved RMS table")
    args = parser.parse_args()
    lines = ["joint,cycle_s,samples,peak_time_s,peak_abs_Nm,rms_Nm"]
    for joint, data, peak, rms in analyze():
        t, val = data[peak]
        lines.append(f"{joint},18.5,{len(data)},{t:.6f},{abs(val):.6f},{rms:.6f}")
        if not args.check and joint.startswith("J2_"):
            print("J2 before and at peak:", data[peak-1:peak+1])
    table = "\n".join(lines) + "\n"
    output = ROOT / "results/cycle_torque.csv"
    if args.check:
        if table != output.read_text(encoding="utf-8"):
            raise ValueError("Saved RMS values differ from the time history")
        print("PASS: six joint peaks and time-weighted RMS torques")
    else:
        output.write_text(table, encoding="utf-8", newline="")


if __name__ == "__main__":
    main()
