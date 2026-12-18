from pathlib import Path

import matplotlib
matplotlib.use("Agg")
from matplotlib import font_manager
import matplotlib.pyplot as plt

# Prefer a local Korean font. No system font files are bundled.
fonts = {f.name for f in font_manager.fontManager.ttflist}
plt.rcParams.update({"font.family": next((name for name in
    ("Pretendard", "Malgun Gothic", "Apple SD Gothic Neo", "Noto Sans CJK KR", "NanumGothic")
    if name in fonts), "sans-serif"), "axes.unicode_minus": False, "font.size": 12})
ROOT = Path(__file__).resolve().parents[1]


def theme(dark):
    if dark:
        return "#111B29", "#F0F6FF", "#B5C8DF", "#304257", "#62B1FF", "#FFAB66", "#4CD8BC"
    return "#F7FAFE", "#102C46", "#425D76", "#D9E3EF", "#096BC6", "#BB500C", "#008273"


def save(fig, name, dark):
    suffix = "-dark" if dark else ""
    fig.savefig(ROOT / "assets" / f"{name}{suffix}.png", dpi=170)
    plt.close(fig)
