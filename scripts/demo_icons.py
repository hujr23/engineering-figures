"""Export the device catalog as an editable gallery and offline draw.io library."""
import argparse
from pathlib import Path

from device_icons import catalog, library_xml
from diagram import Board

ROWS = [
    ("电源与电网", "POWER & GRID",
     ("fire-power", "green-power", "hydropower", "solar-farm", "nuclear-power", "power-grid")),
    ("储能与氢能", "STORAGE & HYDROGEN",
     ("electricity-battery", "energy-storage-tank", "seasonal-storage", "v2g", "electrolyzer", "hydrogen-fuel-cell")),
    ("供热与制冷", "HEATING & COOLING",
     ("heat-pump", "grid-pump", "absorption-chiller", "heating-grid", "nuclear-heat", "thermal-elec-plant")),
    ("建筑与人居", "BUILT ENVIRONMENT",
     ("buildings", "distributed-pv", "data-center", "waste-water", "person", "people")),
]


def rows(keys):
    """Keep new local assets visible even before they have a thematic row."""
    left = set(keys)
    for zh, en, ids in ROWS:
        group = [key for key in ids if key in left]
        if group:
            yield zh, en, group
            left.difference_update(group)
    extra = sorted(left)
    for i in range(0, len(extra), 6):
        yield "其他素材", "OTHER ICONS", extra[i:i+6]


def gallery(out):
    items = {icon.id: icon for icon in catalog()}
    if not items:
        raise ValueError("No device icons")
    out = Path(out)
    target = out / "device-icons"
    files = [target.with_suffix(ext) for ext in (".drawio", ".pdf", ".svg", ".png")]
    library = out / "engineering-icons.xml"
    for path in [*files, library]:
        if path.exists():
            raise FileExistsError(f"Choose a new output directory to preserve {path}")
    groups = list(rows(items))
    b = Board(width=1800, height=116+265*len(groups), mm=380)
    ink, muted, teal = "#102D3C", "#455F6C", "#006C72"
    b.label(45, 20, 920, 64, "工程设备与人物图标", size=42, bold=True, color=ink, align="left")
    b.label(995, 31, 760, 40, f"ENGINEERING FIGURES     /     {len(items)} SVG",
            size=22, bold=True, color=teal, align="right")
    for j, (zh, en, group) in enumerate(groups):
        top = 107+j*265
        b.line((45, top), (1755, top), color="#B7CACE" if j else ink, lw=1.4 if j else 2.5)
        b.label(46, top+85, 200, 45, zh, size=27, bold=True, align="left", color=teal)
        b.label(47, top+132, 201, 30, en, size=15, align="left", color=muted)
        step = 1510 / max(4, len(group))
        for i, key in enumerate(group):
            icon = items[key]
            cx = 245 + step*(i+.5)
            b.icon(key, (cx-90, top+23, 180, 130), key)
            b.label(cx-step*.49, top+167, step*.98, 37, icon.zh, size=23, bold=True, color=ink)
            b.label(cx-step*.49, top+205, step*.98, 28, icon.en, size=18, color=muted)
    b.save(target, dpi=165)
    with library.open("xb") as stream:
        stream.write(library_xml(items.values()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True, help="New gallery directory")
    gallery(parser.parse_args().out)
