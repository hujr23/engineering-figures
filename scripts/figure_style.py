"""Shared print dimensions and live-text exports. Uses no remote fonts."""
from pathlib import Path
import warnings
import sys

# Optional private dependencies next to the skill. No install or network side effects.
root = Path(__file__).resolve().parents[1]
lib = root / ".packages" / f"py{sys.version_info.major}{sys.version_info.minor}"
if lib.is_dir():
    sys.path.insert(0, str(lib))

import matplotlib as mpl
mpl.use("Agg")
from matplotlib import font_manager
import matplotlib.pyplot as plt

INK = "#192F41"
BLUE, RED, GREEN, GOLD, VIOLET = "#2369A1", "#BE492B", "#087E75", "#AD6A12", "#79509B"
PALETTE = (BLUE, RED, GREEN, VIOLET, GOLD, INK)
MM = 1 / 25.4

def fonts():
    installed = {f.name for f in font_manager.fontManager.ttflist}
    opts = ["Microsoft YaHei", "Noto Sans CJK SC", "Source Han Sans SC", "PingFang SC",
            "DengXian", "WenQuanYi Zen Hei", "SimHei", "Arial Unicode MS", "Noto Sans SC"]
    return [name for name in ["Arial", *opts, "DejaVu Sans"] if name in installed]

def style(size=9):
    return mpl.rc_context({
        "font.family": fonts(), "font.size": size, "text.color": INK,
        "axes.labelcolor": INK, "axes.edgecolor": INK, "axes.linewidth": .82,
        "axes.labelsize": size + .5, "axes.labelpad": 4, "axes.axisbelow": True,
        "xtick.direction": "in", "ytick.direction": "in",
        "xtick.color": INK, "ytick.color": INK, "axes.unicode_minus": True,
        "xtick.top": True, "ytick.right": True, "legend.frameon": False,
        "legend.fontsize": size - .5, "legend.handlelength": 2.2,
        "pdf.fonttype": 42, "ps.fonttype": 42, "svg.fonttype": "none",
        "svg.hashsalt": "engineering-figures", "mathtext.fontset": "stixsans",
        "path.simplify": False, "figure.facecolor": "white", "savefig.bbox": None,
        "savefig.facecolor": "white", "text.parse_math": False,
    })

def export(fig, out, dpi=450):
    """Keep the declared physical page size. Treat broken glyphs as errors."""
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    try:
        with warnings.catch_warnings():
            warnings.filterwarnings("error", message=r"Glyph .* missing from font.*")
            fig.canvas.draw()
            renderer = fig.canvas.get_renderer()
            # Ask the axes for rendered bounds. Locators retain unused ticks outside the view.
            for item in [*fig.axes, *fig.texts]:
                box = item.get_tightbbox(renderer)
                if box is None:
                    continue
                if min(box.x0, box.y0, fig.bbox.x1-box.x1, fig.bbox.y1-box.y1) < -1.5:
                    raise ValueError("Content at page boundary. Enlarge layout or move labels.")
            for ext in ("svg", "pdf", "png"):
                path = out.parent / (out.name + "." + ext)
                meta = {"svg": {"Date": None}, "pdf": {"CreationDate": None}}.get(ext, {})
                fig.savefig(path, dpi=dpi, metadata=meta)
    finally:
        plt.close(fig)
