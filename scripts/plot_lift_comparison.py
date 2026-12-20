"""Compare the two J2 estimates on the same 51 lift samples."""
from lift_check import compare_lift
from plot_style import plt, save, theme


def draw(rows, dark):
    bg, ink, sub, grid, blue, orange, teal = theme(dark)
    times, solver, gravity, motion = zip(*rows)
    estimate = [g + a for g, a in zip(gravity, motion)]
    delta = [s - e for s, e in zip(solver, estimate)]
    peak = max(range(len(delta)), key=lambda i: abs(delta[i]))
    fig = plt.figure(figsize=(11.5, 6.6), facecolor=bg)
    fig.text(.045, .918, "스크류 상승 중 어깨 토크", fontsize=20, weight="bold", color=ink)
    fig.text(.955, .918, f"J2  ·  {len(rows)}개 시점", fontsize=14, ha="right", color=sub)
    top = fig.add_axes([.104, .523, .843, .271], facecolor=bg)
    bottom = fig.add_axes([.104, .145, .843, .245], facecolor=bg, sharex=top)
    for ax in (top, bottom):
        ax.set_axisbelow(True)
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, pad=8, labelsize=12, colors=sub)
        ax.grid(axis="y", lw=.85, color=grid)
        ax.set_xlim(1.935, 3.005)
    top.set(ylim=(40, 55.5), yticks=[40, 45, 50, 55])
    top.tick_params(labelbottom=False)
    top.plot(times, estimate, lw=2.8, color=teal, label="질점 모델")
    top.plot(times, solver, ls="none", marker="o", ms=5, mfc=bg, mec=blue,
             mew=1.55, label="RecurDyn")
    top.legend(loc="upper right", bbox_to_anchor=(1.02, 1.35), ncol=2, frameon=False,
               labelcolor=ink, columnspacing=1.35, fontsize=12)
    fig.text(.104, .825, "출력축 토크 (N·m)", color=ink, weight="bold", fontsize=13)
    fig.text(.104, .414, "두 값의 차이 (N·m)   ·   RecurDyn − 질점 모델",
             color=ink, weight="bold", fontsize=13)
    bottom.set(ylim=(-.115, .45), yticks=[-.1, 0, .2, .4],
               xticks=[2, 2.2, 2.4, 2.6, 2.8, 3])
    bottom.axhline(0, color=sub, lw=1)
    bottom.plot(times, delta, lw=2, color=blue, marker="o", ms=3.4)
    bottom.scatter(times[peak], delta[peak], s=85, color=orange, zorder=4)
    bottom.annotate(f"{times[peak]:.3f}초   {delta[peak]:+.3f} N·m",
                    (times[peak], delta[peak]), xytext=(2.055, .275),
                    fontsize=13, weight="bold", color=orange,
                    arrowprops=dict(arrowstyle="-", color=orange, lw=1.5, shrinkB=9))
    mae = sum(map(abs, delta))/len(rows)
    bottom.text(2.985, .275, f"평균 절대차  {mae:.3f} N·m",
                fontsize=13, color=sub, ha="right")
    bottom.set_xlabel("해석 시간 (초)", fontsize=13, color=sub, labelpad=10)
    save(fig, "lift-comparison", dark)


if __name__ == "__main__":
    samples = compare_lift()[1]
    for dark in (False, True):
        draw(samples, dark)
