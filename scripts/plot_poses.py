"""Reconstruct selected UR3 poses from RMD joint frames and the submitted angles."""
import csv
import numpy as np
from math import cos, sin, radians
from plot_style import ROOT, plt, save, theme

def frames():
    # Marker IDs and local Z directions (+Z for J1/J5, +Y for the others) are model-specific.
    model = next((ROOT / "model").glob("*.rmd")).read_text(encoding="utf-8-sig")
    markers = {}
    for key in [190, 186, 182, 178, 174, 138, 162, 166]:
        block = model.split(f"MARKER / {key}\n")[1].split("!")[0]
        markers[key] = np.fromstring(block.split("QP = ")[1].splitlines()[0], sep=",")
    base = np.vstack([[0,0,0], *markers.values()])
    with (ROOT / "data/joint_table.csv").open(encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            p = base.copy()
            for j in range(6, 0, -1):
                theta = radians(float(row[f"J{j}_deg"]))
                c, s = cos(theta), sin(theta)
                rot = ([[c,-s,0],[s,c,0],[0,0,1]] if j in (1,5) else
                       [[c,0,s],[0,1,0],[-s,0,c]])
                p[j+1:] = (p[j+1:] - p[j]) @ np.array(rot).T + p[j]
            ref = [[float(row[f"{name}_{axis}"]) for axis in "xyz"] for name in ("tcp","grip_marker")]
            if not np.allclose(p[-2:], ref, rtol=0, atol=1e-5):
                raise ValueError("TCP or grip position does not match joint_table.csv")
            yield row, p


def main():
    poses = list(frames())
    steps = [(3,"스크류 파지"), (6,"스크류 배치"), (14,"베어링 정렬"), (16,"베어링 삽입")]
    for dark in (False, True):
        bg, ink, sub, grid, blue, orange, teal = theme(dark)
        fig = plt.figure(figsize=(12, 3.65), facecolor=bg)
        fig.text(.035, .865, "UR3의 작업 자세", fontsize=19, weight="bold", color=ink)
        fig.text(.965, .865, "관절 중심과 파지점의 X–Z 평면 투영", ha="right", color=sub)
        for k, (idx, label) in enumerate(steps):
            row,p = poses[idx]
            ax = fig.add_axes([.013 + .245*k,.194,.241,.595], facecolor=bg)
            ax.set_aspect("equal")
            ax.set_xlim(-575, 85)
            ax.set_ylim(-23, 523)
            ax.axis("off")
            x,z = p[:,0],p[:,2]
            ax.axhline(0, color=grid, lw=1.5)
            ax.plot([x[-1]]*2,[0,z[-1]], ls=":", color=sub, lw=1.3)
            ax.plot(x[:7], z[:7], color=blue, lw=8, solid_capstyle="round")
            ax.plot(x[6:], z[6:], color=sub, lw=3.3)
            ax.scatter(x[1:7],z[1:7],s=88, zorder=3, facecolor=bg,edgecolor=blue,lw=2.7)
            ax.plot([-36,36],[0,0],lw=7,color=ink,solid_capstyle="round")
            color = orange if k<2 else teal
            ax.scatter(x[-1],z[-1],s=100,zorder=4,c=color,edgecolor=bg,lw=1.5)
            fig.text(.133+.245*k, .126, label, color=ink, ha="center", fontsize=14, weight="bold")
            fig.text(.133+.245*k, .044, f"{float(row['time_s']):.2f} s", color=sub, ha="center")
        save(fig, "ur3_poses", dark)


if __name__ == "__main__":
    main()
