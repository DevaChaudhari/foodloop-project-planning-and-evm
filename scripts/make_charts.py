"""Rebuild the schedule and cost charts from the two FoodLoop workbooks.

Run from the repo root:  python scripts/make_charts.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
PLAN = ROOT / "data" / "foodloop_planning_baseline.xlsx"
CLOSE = ROOT / "data" / "foodloop_closeout_data.xlsx"
OUT = ROOT / "images"

BLUE, ORANGE = "#257de0", "#f47230"
INK, MUTED, GRID, FLOAT = "#191919", "#666666", "#e6e6e6", "#d0d0d0"
plt.rcParams["font.family"] = ["Segoe UI", "DejaVu Sans"]


def read_activities():
    """Activity list from the Schedule sheet: id, name, duration, predecessors, milestone."""
    ws = load_workbook(PLAN, data_only=True)["Schedule"]
    rows = list(ws.iter_rows(values_only=True))
    head = next(i for i, r in enumerate(rows) if r and r[0] == "ID")
    cols = {name: i for i, name in enumerate(rows[head]) if name}
    acts = []
    for r in rows[head + 1:]:
        if not r[0] or not isinstance(r[cols["Duration (wk)"]], (int, float)) or len(str(r[0])) != 1:
            continue
        preds = str(r[cols["Predecessors"]] or "-").replace(" ", "")
        acts.append({
            "id": r[0], "name": r[cols["Activity"]], "dur": r[cols["Duration (wk)"]],
            "preds": [] if preds == "-" else preds.split(","),
            "milestone": r[cols["Milestone"]] if isinstance(r[cols["Milestone"]], str) else None,
        })
    return acts


def critical_path(acts):
    """Forward and backward pass. Adds ES, EF, LS, LF and total float to each activity."""
    by_id = {a["id"]: a for a in acts}
    for a in acts:  # the sheet lists activities in a workable order, but do not rely on it
        a["ES"] = None
    done = 0
    while done < len(acts):
        for a in acts:
            if a["ES"] is None and all(by_id[p]["ES"] is not None for p in a["preds"]):
                a["ES"] = max((by_id[p]["EF"] for p in a["preds"]), default=0)
                a["EF"] = a["ES"] + a["dur"]
                done += 1
    finish = max(a["EF"] for a in acts)
    for a in sorted(acts, key=lambda x: -x["EF"]):
        succ = [s for s in acts if a["id"] in s["preds"]]
        a["LF"] = min((s["LS"] for s in succ), default=finish)
        a["LS"] = a["LF"] - a["dur"]
        a["float"] = a["LS"] - a["ES"]
    return finish


def draw_gantt(ax, acts, finish, label_size=9):
    order = sorted(acts, key=lambda a: (a["ES"], a["id"]))
    for y, a in enumerate(order):
        crit = a["float"] == 0
        if not crit:
            ax.barh(y, a["float"], left=a["EF"], height=0.34, color=FLOAT, zorder=2)
        ax.barh(y, a["dur"], left=a["ES"], height=0.62, color=ORANGE if crit else BLUE,
                edgecolor="white", linewidth=1, zorder=3)
        if a["milestone"]:
            ax.plot(a["EF"], y, marker="D", ms=6, color=INK, mec="white", mew=1, zorder=4)
            ax.text(a["EF"] + 0.7, y, a["milestone"], va="center", fontsize=label_size - 1, color=MUTED)
    ax.set_yticks(range(len(order)))
    ax.set_yticklabels([f'{a["id"]}  {a["name"]}' for a in order], fontsize=label_size, color=INK)
    ax.invert_yaxis()
    ax.set_xlim(0, finish + 3)
    ax.set_xticks(range(0, int(finish) + 1, 5))
    ax.set_xlabel("Project week", fontsize=label_size, color=MUTED)
    ax.tick_params(axis="x", labelsize=label_size, colors=MUTED, length=0)
    ax.tick_params(axis="y", length=0)
    ax.grid(axis="x", color=GRID, linewidth=1, zorder=0)
    ax.set_axisbelow(True)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.legend(handles=[
        Patch(color=ORANGE, label="Critical path (no float)"),
        Patch(color=BLUE, label="Activity with float"),
        Patch(color=FLOAT, label="Float"),
        Line2D([], [], marker="D", ls="", color=INK, label="Milestone"),
    ], loc="upper right", frameon=False, fontsize=label_size)


def schedule_chart():
    acts = read_activities()
    finish = critical_path(acts)
    fig, ax = plt.subplots(figsize=(11, 6.6), dpi=160)
    draw_gantt(ax, acts, finish)
    path = " > ".join(a["id"] for a in sorted(acts, key=lambda a: a["ES"]) if a["float"] == 0)
    fig.suptitle(f"FoodLoop pilot plan: {finish:g} working weeks, 19 activities",
                 x=0.02, ha="left", fontsize=14, fontweight="bold", color=INK)
    fig.text(0.02, 0.925, f"Critical path {path}", fontsize=9.5, color=MUTED)
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    fig.savefig(OUT / "schedule_gantt.png")
    plt.close(fig)
    return acts, finish


def cost_chart():
    ws = load_workbook(CLOSE, data_only=True)["Cost_Variance"]
    rows = [r for r in ws.iter_rows(values_only=True)]
    head = next(i for i, r in enumerate(rows) if r and "Baseline" in r)
    c = {name: i for i, name in enumerate(rows[head]) if name}
    wps = [r for r in rows[head + 1:] if r[c["WP"]] and str(r[c["WP"]]).startswith("1.")]
    fig, ax = plt.subplots(figsize=(11, 5.6), dpi=160)
    for y, r in enumerate(wps):
        base, actual, var = r[c["Baseline"]], r[c["Actual"]], r[c["Variance"]]
        ax.barh(y - 0.2, base / 1000, height=0.36, color=BLUE, edgecolor="white", zorder=3)
        ax.barh(y + 0.2, actual / 1000, height=0.36, color=ORANGE, edgecolor="white", zorder=3)
        ax.text(max(base, actual) / 1000 + 4, y, f"{var / 1000:+.1f}k", va="center", fontsize=9, color=INK)
    ax.set_yticks(range(len(wps)))
    ax.set_yticklabels([f'{r[c["WP"]]}  {r[c["Name"]]}' for r in wps], fontsize=9.5, color=INK)
    ax.invert_yaxis()
    ax.set_xlabel("Cost ($ thousand)", fontsize=9, color=MUTED)
    ax.tick_params(axis="x", labelsize=9, colors=MUTED, length=0)
    ax.tick_params(axis="y", length=0)
    ax.grid(axis="x", color=GRID, linewidth=1, zorder=0)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.legend(handles=[Patch(color=BLUE, label="Baseline"), Patch(color=ORANGE, label="Actual (simulated delivery)")],
              loc="lower right", frameon=False, fontsize=9.5)
    fig.suptitle("Cost by work package: baseline against the simulated delivery",
                 x=0.02, ha="left", fontsize=14, fontweight="bold", color=INK)
    fig.text(0.02, 0.92, "Label = variance against the base estimate. Delivery figures are a worked scenario, not a live project.",
             fontsize=9.5, color=MUTED)
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    fig.savefig(OUT / "cost_by_work_package.png")
    plt.close(fig)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    acts, finish = schedule_chart()
    cost_chart()
    print(f"Finish: week {finish:g}")
    for a in sorted(acts, key=lambda a: a["ES"]):
        print(f'{a["id"]}  ES {a["ES"]:>2}  EF {a["EF"]:>2}  float {a["float"]:>2}  {a["name"]}')
