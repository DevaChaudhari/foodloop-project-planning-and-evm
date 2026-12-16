"""Draw the planned FoodLoop platform architecture.

Run from the repo root:  python scripts/make_architecture.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

OUT = Path(__file__).resolve().parents[1] / "images" / "architecture.png"
BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
INK, MUTED, PANEL, LINE = "#191919", "#666666", "#f4f6f9", "#c9ced6"
plt.rcParams["font.family"] = ["Segoe UI", "DejaVu Sans"]

SOURCES = [
    ("Growers and farmers", "batch details, harvest date, volume"),
    ("Distributors and wholesalers", "stock levels, orders, expiry dates"),
    ("Warehouses and cold storage", "storage temperature, stock age"),
    ("Food processors", "demand and capacity for seconds"),
    ("Retailers and food service", "demand signals, waste logs"),
    ("Food rescue charities", "pickup capacity and times"),
    ("Organic recyclers", "intake capacity, accepted types"),
    ("Weather and market price feeds", "forecasts, wholesale prices"),
]
OUTPUTS = [
    ("Routing advice", "top 3 destinations per batch"),
    ("At risk alerts", "SMS and email, 3 days or less left"),
    ("Use or move first flags", "for warehouses and cold stores"),
    ("Surplus and donation offers", "to processors, charities, recyclers"),
    ("Waste and impact reports", "kg, cause, site, value recovered"),
]
MODULES = [
    ("Batch tracker and waste log", "register a batch in under 2 minutes"),
    ("Shelf life and routing engine", "estimates days left, ranks destinations"),
    ("Dashboard and alerts", "stock, shelf life and risk by site"),
]


def box(ax, x, y, w, h, title, sub=None, fc="white", ec=LINE, tc=INK, sc=MUTED, ts=11.5):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.8", fc=fc, ec=ec, lw=1.2))
    if sub:
        ax.text(x + 1.4, y + h * 0.64, title, fontsize=ts, fontweight="bold", color=tc, va="center")
        ax.text(x + 1.4, y + h * 0.28, sub, fontsize=ts - 2.3, color=sc, va="center")
    else:
        ax.text(x + w / 2, y + h / 2, title, fontsize=ts, fontweight="bold", color=tc, va="center", ha="center")


def arrow(ax, a, b):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=16, lw=1.6, color=MUTED, shrinkA=0, shrinkB=0))


def main():
    fig = plt.figure(figsize=(12, 12), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 120); ax.set_ylim(0, 120); ax.axis("off")
    ax.text(6, 112.5, "FoodLoop platform architecture", fontsize=30, fontweight="bold", color=INK)
    ax.text(6, 107.6, "How partner data becomes a routing decision for every batch of produce", fontsize=14.5, color=MUTED)

    for x, label in ((6, "DATA SOURCES"), (44, "FOODLOOP PLATFORM"), (87, "WHAT PARTNERS GET")):
        ax.text(x, 100.5, label, fontsize=11, fontweight="bold", color=MUTED)

    ys = [89.5 - i * 10.4 for i in range(len(SOURCES))]
    for (t, s), y in zip(SOURCES, ys):
        box(ax, 6, y, 30, 8.6, t, s, ts=10.8)

    ax.add_patch(FancyBboxPatch((42, 14.5), 37, 84, boxstyle="round,pad=0,rounding_size=1.2", fc=PANEL, ec="none"))
    box(ax, 44, 86.5, 33, 9, "Secure access", "MFA login, partners see only their own data", ts=10.8)
    box(ax, 44, 72.5, 33, 10.5, "Data pipeline", "CSV and API import, validation, cleansing", fc=BLUE, ec=BLUE, tc="white", sc="white")
    for (t, s), y, c in zip(MODULES, (56.5, 43, 29.5), (AQUA, ORANGE, AQUA)):
        box(ax, 44, y, 33, 10.5, t, s)
        ax.add_patch(FancyBboxPatch((44, y), 1.1, 10.5, boxstyle="square,pad=0", fc=ORANGE if "routing" in t else BLUE, ec="none"))
    box(ax, 44, 17, 33, 9, "Cloud hosting", "Azure Australia East, data kept in Australia", ts=10.8)
    for a, b in ((72.5, 67), (56.5, 53.5), (43, 40)):
        arrow(ax, (60.5, a), (60.5, b))

    oys = [80 - i * 13.2 for i in range(len(OUTPUTS))]
    for (t, s), y in zip(OUTPUTS, oys):
        box(ax, 87, y, 28, 9.6, t, s, ts=10.8)

    arrow(ax, (36.6, 57), (41.6, 57))
    arrow(ax, (79.4, 57), (86.4, 57))
    ax.plot([86.4 - 3.5] * 2, [oys[-1] + 4.8, oys[0] + 4.8], color=MUTED, lw=1.6)
    for y in oys:
        arrow(ax, (82.9, y + 4.8), (86.6, y + 4.8))

    ax.text(6, 5.5, "Devendra Chaudhari", fontsize=13, fontweight="bold", color=INK)
    ax.text(115, 5.5, "Planned architecture for a concept project", fontsize=12, color=MUTED, ha="right")
    fig.savefig(OUT, facecolor="white")


if __name__ == "__main__":
    main()
