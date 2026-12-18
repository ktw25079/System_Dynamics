"""Compare archived torque-component choices for the same simulation run."""
import csv
from plot_style import ROOT, plt, save, theme


def read_peaks(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return {row["joint"]: row for row in csv.DictReader(stream)}


def main():
    old = read_peaks(ROOT / "data/original/motor_capacity_summary.csv")
    current = read_peaks(ROOT / "results/motor_capacity_summary.csv")
    joints = ["J1_Base", "J2_Shoulder", "J3_Elbow", "J4_Wrist1", "J5_Wrist2", "J6_Wrist3"]
    if set(old) != set(joints) or set(current) != set(joints):
        raise ValueError("Expected the same six joints in both summaries")
    if any(current[j]["axis_component"] != "TZ" for j in joints):
        raise ValueError("Corrected torque must use local TZ for every joint")
    before = [float(old[j]["required_peak_abs_torque_Nm"]) for j in joints]
    after = [float(current[j]["required_peak_abs_torque_Nm"]) for j in joints]
    for dark in (False, True):
        bg, ink, sub, line, blue, orange, teal = theme(dark)
        fig = plt.figure(figsize=(11.5, 4.9), facecolor=bg)
        fig.text(.042, .89, "UR3 관절별 최대 토크", fontsize=19, weight="bold", color=ink)
        fig.text(.96, .89, "0–18.5 s     /     관절당 901개 시점", ha="right", color=sub)
        ax = fig.add_axes([.068, .135, .886, .63], facecolor=bg)
        ax.set_axisbelow(True)
        ax.grid(axis="x", color=line)
        ax.set_xlim(0, 61)
        ax.set_ylim(5.6, -.6)
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, colors=sub, pad=9)
        ax.set_yticks(range(6), ["J1", "J2", "J3", "J4", "J5", "J6"])
        ax.set_xticks(range(0, 61, 10))
        old_color = "#8EA6C1" if dark else "#8DA5BF"
        for j, (a, b) in enumerate(zip(before, after)):
            ax.barh(j-.14, a, .205, color=old_color, label="기존 성분" if not j else None)
            ax.barh(j+.14, b, .205, color=blue, label="회전축 TZ" if not j else None)
            label = f"{a:.3f}  →  {b:.3f}" if abs(a-b) > 1e-6 else f"{b:.3f}"
            ax.text(max(a,b)+.85, j, label, va="center", fontsize=12, color=ink,
                    weight="bold" if j == 1 else "normal")
        ax.legend(frameon=False, ncol=2, loc="lower left", borderaxespad=0,
                  bbox_to_anchor=(0, .99), labelcolor=sub, fontsize=11, handlelength=1.35)
        ax.text(1, 1.04, "최대 절댓값 (N·m)", color=sub, ha="right", transform=ax.transAxes, fontsize=11)
        save(fig, "torque_comparison", dark)


if __name__ == "__main__":
    main()
