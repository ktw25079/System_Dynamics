"""Plot stored local-axis torque samples; does not run the dynamics solver."""
import csv
from plot_style import ROOT, plt, save, theme


def main():
    series = {}
    with (ROOT / "results/torque_timeseries.csv").open(newline="") as stream:
        for row in csv.DictReader(stream):
            if row["axis_component"] != "TZ":
                raise ValueError("Expected local rotation-axis component TZ")
            series.setdefault(row["joint"], []).append(
                (float(row["time_s"]), float(row["axis_torque_Nm"])))
    if len(series) != 6:
        raise ValueError("Expected six joints")
    for dark in (False, True):
        bg, ink, sub, line, blue, orange, teal = theme(dark)
        fig, axes = plt.subplots(3, 2, figsize=(11.5, 8.1), sharex=True, facecolor=bg)
        fig.subplots_adjust(left=.08, right=.965, top=.845, bottom=.085, hspace=.54, wspace=.24)
        fig.text(.033, .93, "회전축 토크의 시간 변화", color=ink, fontsize=19, weight="bold")
        fig.text(.965, .93, "토크 (N·m)    /    관절마다 세로축 범위가 다름", ha="right", color=sub)
        names = ["베이스", "어깨", "팔꿈치", "손목 1", "손목 2", "손목 3"]
        for i, (ax, (joint, samples)) in enumerate(zip(axes.flat, sorted(series.items()))):
            times, torques = zip(*samples)
            peak = max(range(len(torques)), key=lambda k: abs(torques[k]))
            ax.set_facecolor(bg)
            ax.spines[:].set_visible(False)
            ax.tick_params(colors=sub, length=0, labelsize=11, pad=6)
            ax.set_axisbelow(True)
            ax.grid(color=line)
            ax.axhline(0, color=sub, lw=.8)
            ax.set_xlim(0,18.5)
            ax.set_xticks([0, 5, 10, 15, 18.5], ["0", "5", "10", "15", "18.5"])
            ax.margins(y=.12)
            ax.plot(times, torques, color=blue, linewidth=1.65)
            ax.scatter(times[peak], torques[peak], color=orange, edgecolor=bg, s=65, zorder=3)
            ax.set_title(f"J{i+1}  {names[i]}", loc="left", color=ink, weight="bold", fontsize=14, pad=11)
            ax.set_title(f"{times[peak]:.3f} s   /   {torques[peak]:+.3f} N·m",
                         loc="right", color=orange, fontsize=11.6, pad=11)
        fig.text(.51, .02, "해석 시간 (s)", color=sub, ha="center")
        save(fig, "joint_torque", dark)


if __name__ == "__main__":
    main()
