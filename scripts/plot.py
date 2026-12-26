"""Render one scientific figure from a JSON spec and a tidy CSV/XLSX table."""
import argparse
import csv
from datetime import datetime
import json
from pathlib import Path
import math

from figure_style import INK, MM, PALETTE, export, plt, style
import matplotlib.dates as mdates
from matplotlib.ticker import AutoMinorLocator
import numpy as np

def read_table(path, sheet=None):
    """Columns must have unique headers. Preserve order and blank Y cells."""
    book = None
    if path.suffix.lower() == ".xlsx":
        import openpyxl
        book = openpyxl.load_workbook(path, read_only=True, data_only=True)
        try:
            if sheet is None and len(book.sheetnames) != 1:
                raise ValueError(f"Specify sheet from {book.sheetnames}")
            rows = list((book[sheet] if sheet else book.worksheets[0]).values)
        finally:
            book.close()
    elif path.suffix.lower() == ".csv":
        with path.open(encoding="utf-8-sig", newline="") as stream:
            rows = list(csv.reader(stream))
    else:
        raise ValueError("Use UTF-8 CSV or XLSX")
    if len(rows) < 2:
        raise ValueError("No observations")
    names = [str(v).strip() if v is not None else "" for v in rows[0]]
    if "" in names or len(names) != len(set(names)):
        raise ValueError("Blank or duplicate header")
    cols = {name: [] for name in names}
    for i, row in enumerate(rows[1:], 2):
        if len(row) != len(names):
            raise ValueError(f"Row {i}: wrong number of cells")
        for name, v in zip(names, row):
            cols[name].append(v)
    return cols

def numbers(col, name, allow_missing=False):
    values = []
    for row, value in enumerate(col, 2):
        if allow_missing and (value is None or str(value).strip().lower() in {"", "na", "nan"}):
            values.append(np.nan)
            continue
        try:
            val = float(value)
            if not math.isfinite(val):
                raise ValueError
        except (TypeError, ValueError):
            raise ValueError(f"{name}, row {row}: expected finite number, got {value!r}") from None
        values.append(val)
    return np.asarray(values)

def load_spec(src):
    src = Path(src)
    spec = json.loads(src.read_text(encoding="utf-8-sig"))
    if not all(str(spec.get(k) or "").strip() for k in ("data", "xlabel", "ylabel", "x", "series")):
        raise ValueError("Set data, x, xlabel, ylabel and one or more series")
    cols = read_table(src.parent / spec["data"], spec.get("sheet"))
    return spec, cols

def duration_matrix(total, parts, dt_h):
    """Return common sort, bin edges and sorted rows, never a per-column sort."""
    if not math.isfinite(dt_h) or dt_h <= 0:
        raise ValueError("Positive step_h required")
    if not np.isfinite(parts).all() or not np.isfinite(total).all() or np.min(parts) < 0:
        raise ValueError("Stack requires complete, nonnegative contributions")
    delta = np.abs(parts.sum(axis=0) - total)
    if not np.allclose(parts.sum(axis=0), total, rtol=1e-6, atol=1e-8):
        raise ValueError(f"Unbalanced stack at data row {delta.argmax()+2}, max residual {delta.max():.6g}")
    idx = np.argsort(-total, kind="stable")
    edges = np.arange(len(idx)+1)*dt_h
    values = parts[:, idx]
    if not np.allclose(values @ np.diff(edges), parts.sum(axis=1)*dt_h, rtol=1e-9, atol=1e-9):
        raise ValueError("Energy changed in duration curve")
    return idx, edges, values

def x_values(spec, cols):
    name = spec["x"]
    raw = cols[name]
    kind = spec.get("xkind", "number")
    if kind == "time":
        times = [datetime.fromisoformat(str(v)) for v in raw]
        if any(t.tzinfo for t in times):
            raise ValueError("Normalize timestamps to one declared time zone first")
        x = mdates.date2num(times)
    elif kind == "category":
        if any(v is None or not str(v).strip() for v in raw):
            raise ValueError("Empty category")
        x = np.arange(len(raw), dtype=float)
    elif kind == "number":
        x = numbers(raw, name)
    else:
        raise ValueError("xkind must be number, time or category")
    if kind == "time" or "step" in spec or spec.get("mode") == "duration":
        if kind == "category":
            raise ValueError("Regular sampling requires numeric hours or ISO timestamps")
        delta = np.diff(x)*(24 if kind == "time" else 1)
        expected = spec.get("step_h") if spec.get("mode") == "duration" else spec.get("step")
        if np.any(delta <= 0):
            raise ValueError("Non-increasing time or duplicate timestamp")
        if expected is not None and (not math.isfinite(expected) or expected <= 0 or
                                     not np.allclose(delta, expected, rtol=1e-7, atol=1e-8)):
            raise ValueError(f"Irregular spacing: expected {expected}. Insert explicit gaps, do not interpolate silently.")
    return x

def series_data(s, cols):
    y = numbers(cols[s["y"]], s["y"], True)
    if np.isnan(y).all():
        raise ValueError(f"No valid Y for {s['y']}")
    err = {}
    for key in ("xerr","yerr","lo","hi"):
        if key in s:
            if not str(s.get("meaning") or "").strip():
                raise ValueError(f"Define uncertainty meaning for {s['y']}")
            arr = numbers(cols[s[key]], s[key], True)
            if not np.isfinite(arr[np.isfinite(y)]).all():
                raise ValueError(f"Missing uncertainty at a valid observation: {key}")
            if key.endswith("err") and np.any(arr < 0):
                raise ValueError(f"{key} must be a nonnegative half-width")
            err[key] = arr
    if ("lo" in err) != ("hi" in err):
        raise ValueError("Band requires both lo and hi")
    if "lo" in err and np.any(err["lo"] > err["hi"]):
        raise ValueError("Lower bound exceeds upper bound")
    return y, err

def write_csv(path, names, rows):
    with Path(path).open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(names)
        writer.writerows(rows)

def render(src, out):
    spec, cols = load_spec(src)
    out = Path(out)
    mode = spec.get("mode", "xy")
    if mode not in ("xy", "bar", "stack", "duration"):
        raise ValueError("Unknown mode")
    x, series = x_values(spec, cols), spec["series"]
    values = [series_data(s, cols) for s in series]
    audit = {"input": Path(spec["data"]).name, "rows": len(x), "mode": mode,
             "series": [{"y": s["y"], "missing": int(np.isnan(y).sum()),
                         "meaning": s.get("meaning")} for s,(y,_) in zip(series, values)]}
    stacked = mode in ("stack","duration")
    if stacked and any(err for _,err in values):
        raise ValueError("Use XY mode to show uncertainty separately")
    labels = [s.get("label", s["y"]) for s in series]
    colors = [s.get("color", PALETTE[i%len(PALETTE)]) for i,s in enumerate(series)]
    if spec.get("xkind") == "category" and mode != "bar":
        raise ValueError("category is for bar groups")
    table = None
    with style(spec.get("font_pt", 9)):
        w, h = spec.get("mm", [138, 85])
        fig, ax = plt.subplots(figsize=(w*MM,h*MM), layout="constrained", dpi=150)
        fig.get_layout_engine().set(w_pad=.085, h_pad=.08)
        if stacked:
            parts = np.stack([y for y,_ in values])
            if not np.isfinite(parts).all() or np.min(parts) < 0:
                raise ValueError("Stack cannot silently count missing or signed values as positive")
            if mode == "duration":
                t = numbers(cols[spec["total"]], spec["total"])
                order, edges, data = duration_matrix(t, parts, spec["step_h"])
                cum = np.zeros(len(x))
                for line, label, color in zip(data, labels, colors):
                    ax.stairs(cum+line, edges, baseline=cum, fill=True, color=color,
                              label=label, lw=0)
                    cum += line
                    ax.stairs(cum, edges, baseline=None, color="white", lw=.56)
                ax.stairs(t[order], edges, baseline=None, lw=1.1, color=INK,
                          label=spec.get("total_label","Total"))
                ax.set_xlim(0, edges[-1])
                audit["integral_y_hours"] = (data @ np.diff(edges)).tolist()
                audit["duration_h"] = float(edges[-1])
                table = (["start_h","end_h","source_row",spec["total"]]+[s["y"] for s in series],
                         zip(edges[:-1], edges[1:], order+2, t[order], *data))
            else:
                if np.any(np.diff(x) <= 0):
                    raise ValueError("Chronological stack requires increasing X")
                if "total" in spec:
                    t = numbers(cols[spec["total"]], spec["total"])
                    if not np.allclose(t, parts.sum(axis=0), rtol=1e-6, atol=1e-8):
                        raise ValueError("Contributions do not match total")
                ax.stackplot(x, *parts, colors=colors, labels=labels, lw=.45, edgecolor="white")
                ax.set_xlim(x[0],x[-1])
            ax.set_ylim(bottom=0)
        else:
            for i, (s,(y,err),label,c) in enumerate(zip(series,values,labels,colors)):
                if mode == "bar":
                    if "xerr" in err or "lo" in err:
                        raise ValueError("Bars accept yerr only")
                    if spec.get("xkind") != "category":
                        raise ValueError("Use xkind=category for grouped bars")
                    bw = .78 / len(series)
                    ax.bar(x+bw*(i-(len(series)-1)/2), y, width=bw*.94, color=c,
                           label=label, yerr=err.get("yerr"), capsize=2, ecolor=INK,
                           error_kw={"lw":.85})
                    continue
                if "lo" in err:
                    if np.any(np.diff(x) <= 0):
                        raise ValueError("Bands require strictly increasing X")
                    ax.fill_between(x, err["lo"], err["hi"], where=np.isfinite(y),
                                    color=c, alpha=.16, linewidth=0)
                kind = s.get("kind","line")
                if kind not in ("line","scatter","step"):
                    raise ValueError(f"Unknown series kind {kind}")
                marker = s.get("marker", "o" if kind=="scatter" else "")
                if kind=="scatter" and not marker:
                    raise ValueError("Scatter points require a marker")
                ax.errorbar(x,y, label=label, color=c, linewidth=s.get("lw",1.35),
                    linestyle="none" if kind=="scatter" else s.get("ls","-"),
                    drawstyle="steps-post" if kind=="step" else "default",
                    marker=marker, markersize=s.get("ms",4.2), markeredgewidth=.95,
                    markerfacecolor=s.get("fill","white"), capsize=2.1, elinewidth=.88,
                    yerr=err.get("yerr"), xerr=err.get("xerr"), zorder=s.get("z",3))
        if mode == "bar":
            ax.set_xticks(x, [str(v) for v in cols[spec["x"]]])
            if "ylim" in spec and not min(spec["ylim"]) <= 0 <= max(spec["ylim"]):
                raise ValueError("Bar baseline must include zero")
            ax.axhline(0, color=INK, lw=.7)
        elif spec.get("xkind") == "time" and mode != "duration":
            loc = mdates.AutoDateLocator(minticks=3,maxticks=7)
            ax.xaxis.set_major_locator(loc)
            ax.xaxis.set_major_formatter(mdates.ConciseDateFormatter(loc))
        else:
            ax.xaxis.set_minor_locator(AutoMinorLocator(2))
        ax.yaxis.set_minor_locator(AutoMinorLocator(2))
        ax.tick_params(which="major", length=4, pad=4, width=.78)
        ax.tick_params(which="minor", length=2.1, width=.58)
        for ref in spec.get("guides", []):
            if ref["axis"] not in ("x","y"):
                raise ValueError("guide.axis is x or y")
            draw = ax.axhline if ref["axis"]=="y" else ax.axvline
            draw(ref["value"], color=ref.get("color","#61737F"), ls=ref.get("ls","--"),
                 lw=.9, label=ref.get("label"), zorder=2.2)
        for note in spec.get("notes", []):
            ax.annotate(note["text"], xy=note["xy"], xytext=note.get("offset",[5,8]),
                        textcoords="offset points", ha=note.get("ha","left"),
                        fontsize=spec.get("font_pt",9)-.4, color=note.get("color",INK))
        for axis in ("x","y"):
            if axis+"ticks" in spec:
                getattr(ax,"set_"+axis+"ticks")(spec[axis+"ticks"])
            if axis+"lim" in spec:
                getattr(ax,"set_"+axis+"lim")(*spec[axis+"lim"])
        ax.set(xlabel=spec["xlabel"], ylabel=spec["ylabel"])
        if spec.get("legend","best") != "none":
            loc = spec.get("legend","best")
            kw = {"loc":"lower center", "bbox_to_anchor":(.5,1.018)} if loc=="above" else {"loc":loc}
            ax.legend(**kw, ncols=spec.get("ncol",1), columnspacing=1.4, borderaxespad=.32)
        audit.update({"size_mm":[w,h], "limits":[list(ax.get_xlim()),list(ax.get_ylim())]})
        export(fig, out, spec.get("dpi",450))
    if table:
        write_csv(out.parent/(out.name+".sorted.csv"), *table)
    (out.parent/(out.name+".audit.json")).write_text(json.dumps(audit,ensure_ascii=False,indent=2),
                                                      encoding="utf-8")
    return audit

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("spec",type=Path)
    parser.add_argument("--out",type=Path,required=True,help="Output file stem, without extension")
    args = parser.parse_args()
    print(json.dumps(render(args.spec,args.out),ensure_ascii=False))
