"""Generate 5 data-driven Power BI dashboard page previews from reports/analysis_results.json."""

from __future__ import annotations

import json
from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from matplotlib.patches import FancyBboxPatch
import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RESULTS_PATH = PROJECT_ROOT / "reports" / "analysis_results.json"
PREVIEW_DIR = PROJECT_ROOT / "powerbi" / "dashboard_preview"

plt.rcParams["font.sans-serif"] = "DejaVu Sans"
plt.rcParams["axes.edgecolor"] = "#CBD5E1"
plt.rcParams["axes.linewidth"] = 0.8


def _style_ax(ax, title: str):
    ax.set_facecolor("#FFFFFF")
    ax.set_title(title, fontsize=11, fontweight="bold", color="#0F172A", loc="left", pad=8)
    ax.tick_params(colors="#334155", labelsize=8.5)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="x", linestyle="--", alpha=0.35, color="#94A3B8")


def _draw_kpi_card(ax, label: str, value: str, accent: str = "#1D4ED8"):
    ax.axis("off")
    ax.add_patch(FancyBboxPatch((0.02, 0.05), 0.96, 0.90, boxstyle="round,pad=0.02,rounding_size=0.08",
                                facecolor="#FFFFFF", edgecolor="#CBD5E1", linewidth=1.1, transform=ax.transAxes))
    ax.add_patch(FancyBboxPatch((0.02, 0.86), 0.96, 0.09, boxstyle="round,pad=0.0,rounding_size=0.04",
                                facecolor=accent, edgecolor="none", transform=ax.transAxes))
    ax.text(0.5, 0.56, value, fontsize=15, fontweight="bold", color="#0F172A",
            ha="center", va="center", transform=ax.transAxes)
    ax.text(0.5, 0.23, label, fontsize=8.5, fontweight="bold", color="#475569",
            ha="center", va="center", transform=ax.transAxes)


def build_page1(data: dict, out_dir: Path):
    kpi = data["executive_kpis"]
    months = data["monthly_trends"]
    airlines = data["airlines"]
    routes = data["top_10_worst_routes_min500"][:5]
    dist = data["delay_distribution"]

    fig = plt.figure(figsize=(16, 9.5), dpi=150, facecolor="#F1F5F9")
    fig.suptitle("PAGE 1 — EXECUTIVE OVERVIEW (2024 US BTS Flight Operations)", fontsize=15, fontweight="bold", color="#0F172A", y=0.97)
    outer = gridspec.GridSpec(2, 1, height_ratios=[0.85, 4.2], hspace=0.22, left=0.05, right=0.97, top=0.91, bottom=0.06)
    gs_cards = gridspec.GridSpecFromSubplotSpec(1, 6, subplot_spec=outer[0], wspace=0.18)
    gs_charts = gridspec.GridSpecFromSubplotSpec(2, 2, subplot_spec=outer[1], hspace=0.38, wspace=0.42)

    cards = [
        ("Total Flights", f"{kpi['Total_Flights']:,}", "#1E3A8A"),
        ("Completed Flights", f"{kpi['Completed_Flights']:,}", "#047857"),
        ("Cancelled Flights", f"{kpi['Cancelled_Flights']:,}", "#B91C1C"),
        ("Cancellation Rate", f"{kpi['Cancellation_Rate_Pct']:.2f}%", "#DC2626"),
        ("Avg Dep Delay", f"{kpi['Avg_Departure_Delay_Min']:.2f} min", "#D97706"),
        ("Avg Arr Delay", f"{kpi['Avg_Arrival_Delay_Min']:.2f} min", "#7C3AED"),
    ]
    for i, (lbl, val, col) in enumerate(cards):
        _draw_kpi_card(fig.add_subplot(gs_cards[0, i]), lbl, val, col)

    # Monthly volume & cancellation trend
    ax1 = fig.add_subplot(gs_charts[0, 0])
    m_names = [m["Month_Name"][:3] for m in months]
    vols = [m["Total_Flights"] / 1000.0 for m in months]
    cr = [m["Cancellation_Rate_Pct"] for m in months]
    ax1.bar(m_names, vols, color="#3B82F6", alpha=0.85, label="Flights (K)")
    _style_ax(ax1, "Monthly Flight Volume (K) & Cancellation Rate (%)")
    ax1.grid(axis="y", linestyle="--", alpha=0.35)
    ax1.set_ylabel("Flights (Thousands)", fontsize=8.5, color="#1D4ED8")
    ax1b = ax1.twinx()
    ax1b.plot(m_names, cr, color="#DC2626", marker="o", linewidth=2, label="Cancel Rate (%)")
    ax1b.set_ylabel("Cancel Rate (%)", fontsize=8.5, color="#DC2626")
    ax1b.spines["top"].set_visible(False)

    # Avg Arrival Delay by Airline
    ax2 = fig.add_subplot(gs_charts[0, 1])
    a_sorted = sorted(airlines, key=lambda x: x["Avg_Arrival_Delay_Min"])
    colors = ["#DC2626" if x["Avg_Arrival_Delay_Min"] > 10 else ("#2563EB" if x["Avg_Arrival_Delay_Min"] >= 0 else "#059669") for x in a_sorted]
    ax2.barh([x["Airline_Code"] for x in a_sorted], [x["Avg_Arrival_Delay_Min"] for x in a_sorted], color=colors)
    _style_ax(ax2, "Average Arrival Delay by Airline (min)")
    ax2.axvline(0, color="#334155", linewidth=0.9)

    # Top 5 worst routes
    ax3 = fig.add_subplot(gs_charts[1, 0])
    r_rev = list(reversed(routes))
    ax3.barh([r["Route_Code"] for r in r_rev], [r["Avg_Arrival_Delay_Min"] for r in r_rev], color="#B91C1C")
    _style_ax(ax3, "Top 5 Worst Routes by Avg Arrival Delay (min, >=500 Flights)")
    for idx, r in enumerate(r_rev):
        ax3.text(r["Avg_Arrival_Delay_Min"] + 0.9, idx, f"{r['Avg_Arrival_Delay_Min']:.1f}m | {r['Cancellation_Rate_Pct']:.2f}%",
                 va="center", fontsize=8, color="#0F172A")
    ax3.set_xlim(0, max(r["Avg_Arrival_Delay_Min"] for r in r_rev) * 1.38)

    # Flight status distribution
    ax4 = fig.add_subplot(gs_charts[1, 1])
    d_sorted = sorted(dist, key=lambda x: -x["Flight_Count"])
    ax4.barh([d["Delay_Category"] for d in reversed(d_sorted)], [d["Share_Pct"] for d in reversed(d_sorted)], color="#4F46E5")
    _style_ax(ax4, "Flight Arrival Status Distribution (% of All Scheduled Flights)")
    for idx, d in enumerate(reversed(d_sorted)):
        ax4.text(d["Share_Pct"] + 0.8, idx, f"{d['Share_Pct']:.2f}% ({d['Flight_Count']:,})", va="center", fontsize=8)
    ax4.set_xlim(0, 88)

    fig.savefig(out_dir / "page1_executive_overview.png", dpi=150)
    plt.close(fig)


def build_page2(data: dict, out_dir: Path):
    airlines = data["airlines"]
    fig = plt.figure(figsize=(16, 9.5), dpi=150, facecolor="#F1F5F9")
    fig.suptitle("PAGE 2 — AIRLINE PERFORMANCE (15 US Reporting Carriers, 2024)", fontsize=15, fontweight="bold", color="#0F172A", y=0.97)
    gs = gridspec.GridSpec(2, 2, hspace=0.35, wspace=0.25, left=0.14, right=0.96, top=0.90, bottom=0.07)

    by_dep = sorted(airlines, key=lambda x: x["Avg_Departure_Delay_Min"])
    ax1 = fig.add_subplot(gs[0, 0])
    ax1.barh([f"{x['Airline_Code']} - {x['Airline_Name'][:18]}" for x in by_dep], [x["Avg_Departure_Delay_Min"] for x in by_dep], color="#D97706")
    _style_ax(ax1, "Average Departure Delay by Airline (min)")

    by_arr = sorted(airlines, key=lambda x: x["Avg_Arrival_Delay_Min"])
    ax2 = fig.add_subplot(gs[0, 1])
    ax2.barh([x["Airline_Code"] for x in by_arr], [x["Avg_Arrival_Delay_Min"] for x in by_arr], color="#7C3AED")
    ax2.axvline(0, color="#334155", linewidth=0.9)
    _style_ax(ax2, "Average Arrival Delay by Airline (min)")

    by_canc = sorted(airlines, key=lambda x: x["Cancellation_Rate_Pct"])
    ax3 = fig.add_subplot(gs[1, 0])
    ax3.barh([f"{x['Airline_Code']} - {x['Airline_Name'][:18]}" for x in by_canc], [x["Cancellation_Rate_Pct"] for x in by_canc], color="#DC2626")
    _style_ax(ax3, "Cancellation Rate by Airline (%)")

    by_vol = sorted(airlines, key=lambda x: x["Total_Flights"])
    ax4 = fig.add_subplot(gs[1, 1])
    ax4.barh([x["Airline_Code"] for x in by_vol], [x["Total_Flights"] / 1000.0 for x in by_vol], color="#0284C7")
    _style_ax(ax4, "Scheduled Flight Volume by Airline (Thousands)")

    fig.savefig(out_dir / "page2_airline_performance.png", dpi=150)
    plt.close(fig)


def build_page3(data: dict, out_dir: Path):
    orig = list(reversed(data["top_15_worst_origin_airports"][:10]))
    dest = list(reversed(data["top_15_worst_dest_airports"][:10]))
    canc = list(reversed(data["top_15_worst_cancel_origin_airports"][:10]))

    fig = plt.figure(figsize=(16, 9.5), dpi=150, facecolor="#F1F5F9")
    fig.suptitle("PAGE 3 — AIRPORT PERFORMANCE (>=1,000 Flights Threshold, 2024)", fontsize=15, fontweight="bold", color="#0F172A", y=0.97)
    gs = gridspec.GridSpec(2, 2, hspace=0.35, wspace=0.28, left=0.14, right=0.96, top=0.90, bottom=0.07)

    ax1 = fig.add_subplot(gs[0, 0])
    ax1.barh([f"{x['Airport_Code']} ({x['State']})" for x in orig], [x["Avg_Departure_Delay_Min"] for x in orig], color="#EA580C")
    _style_ax(ax1, "Top 10 Worst Origin Airports — Avg Departure Delay (min)")

    ax2 = fig.add_subplot(gs[0, 1])
    ax2.barh([f"{x['Airport_Code']} ({x['State']})" for x in dest], [x["Avg_Arrival_Delay_Min"] for x in dest], color="#7C3AED")
    _style_ax(ax2, "Top 10 Worst Destination Airports — Avg Arrival Delay (min)")

    ax3 = fig.add_subplot(gs[1, 0])
    ax3.barh([f"{x['Airport_Code']} ({x['State']})" for x in canc], [x["Cancellation_Rate_Pct"] for x in canc], color="#DC2626")
    _style_ax(ax3, "Top 10 Highest Cancellation Rate Origin Airports (%)")

    ax4 = fig.add_subplot(gs[1, 1])
    pts = data["top_15_worst_origin_airports"]
    ax4.scatter([x["Avg_Departure_Delay_Min"] for x in pts], [x["Cancellation_Rate_Pct"] for x in pts],
                s=[max(40, np.sqrt(x["Total_Flights"]) * 0.8) for x in pts], color="#2563EB", alpha=0.7, edgecolors="#0F172A")
    for x in pts:
        if x["Total_Flights"] > 50000 or x["Cancellation_Rate_Pct"] > 4 or x["Avg_Departure_Delay_Min"] > 23:
            ax4.annotate(x["Airport_Code"], (x["Avg_Departure_Delay_Min"], x["Cancellation_Rate_Pct"]), fontsize=8.5, fontweight="bold")
    _style_ax(ax4, "Origin Airport Delay vs Cancellation Rate (Bubble = Flight Volume)")
    ax4.set_xlabel("Avg Departure Delay (min)", fontsize=8.5)
    ax4.set_ylabel("Cancellation Rate (%)", fontsize=8.5)

    fig.savefig(out_dir / "page3_airport_performance.png", dpi=150)
    plt.close(fig)


def build_page4(data: dict, out_dir: Path):
    routes = data["top_10_worst_routes_min500"]
    bands = data["distance_bands"]

    fig = plt.figure(figsize=(16, 9.5), dpi=150, facecolor="#F1F5F9")
    fig.suptitle("PAGE 4 — ROUTE & DISTANCE BAND ANALYSIS (>=500 Flights Threshold, 2024)", fontsize=15, fontweight="bold", color="#0F172A", y=0.97)
    gs = gridspec.GridSpec(2, 2, hspace=0.36, wspace=0.28, left=0.10, right=0.96, top=0.90, bottom=0.07)

    r_rev = list(reversed(routes))
    ax1 = fig.add_subplot(gs[0, 0])
    ax1.barh([r["Route_Code"] for r in r_rev], [r["Avg_Arrival_Delay_Min"] for r in r_rev], color="#B91C1C")
    _style_ax(ax1, "Top 10 Worst Routes — Avg Arrival Delay (min)")

    ax2 = fig.add_subplot(gs[0, 1])
    r_canc = sorted(routes, key=lambda x: x["Cancellation_Rate_Pct"])
    ax2.barh([r["Route_Code"] for r in r_canc], [r["Cancellation_Rate_Pct"] for r in r_canc], color="#DC2626")
    _style_ax(ax2, "Cancellation Rate on Top 10 Delayed Routes (%)")

    ax3 = fig.add_subplot(gs[1, 0])
    r_vol = sorted(routes, key=lambda x: x["Total_Flights"])
    ax3.barh([r["Route_Code"] for r in r_vol], [r["Total_Flights"] for r in r_vol], color="#0284C7")
    _style_ax(ax3, "Flight Volume on Top 10 Worst Routes")

    ax4 = fig.add_subplot(gs[1, 1])
    x = np.arange(len(bands))
    w = 0.35
    ax4.bar(x - w / 2, [b["Avg_Departure_Delay_Min"] for b in bands], width=w, label="Avg Dep Delay (m)", color="#D97706")
    ax4.bar(x + w / 2, [b["Avg_Arrival_Delay_Min"] for b in bands], width=w, label="Avg Arr Delay (m)", color="#7C3AED")
    ax4.set_xticks(x)
    ax4.set_xticklabels([b["Distance_Band"] for b in bands], fontsize=8.5)
    ax4.legend(frameon=False, fontsize=8.5)
    _style_ax(ax4, "Delays by Haul Distance Band")

    fig.savefig(out_dir / "page4_route_analysis.png", dpi=150)
    plt.close(fig)


def build_page5(data: dict, out_dir: Path):
    months = data["monthly_trends"]
    canc_reasons = data["cancellation_reasons"]
    m_names = [m["Month_Name"][:3] for m in months]

    fig = plt.figure(figsize=(16, 9.5), dpi=150, facecolor="#F1F5F9")
    fig.suptitle("PAGE 5 — MONTHLY & SEASONAL TRENDS (Jan–Dec 2024)", fontsize=15, fontweight="bold", color="#0F172A", y=0.97)
    gs = gridspec.GridSpec(2, 2, hspace=0.35, wspace=0.25, left=0.07, right=0.96, top=0.90, bottom=0.07)

    ax1 = fig.add_subplot(gs[0, 0])
    ax1.plot(m_names, [m["Avg_Departure_Delay_Min"] for m in months], marker="o", linewidth=2.2, color="#D97706", label="Avg Dep Delay")
    ax1.plot(m_names, [m["Avg_Arrival_Delay_Min"] for m in months], marker="s", linewidth=2.2, color="#7C3AED", label="Avg Arr Delay")
    ax1.axhline(0, color="#64748B", linewidth=0.8, linestyle="--")
    ax1.legend(frameon=False, fontsize=8.5)
    _style_ax(ax1, "Monthly Departure vs Arrival Delays (min)")
    ax1.grid(axis="y", linestyle="--", alpha=0.35)

    ax2 = fig.add_subplot(gs[0, 1])
    ax2.fill_between(range(len(m_names)), [m["Cancellation_Rate_Pct"] for m in months], color="#FCA5A5", alpha=0.5)
    ax2.plot(m_names, [m["Cancellation_Rate_Pct"] for m in months], marker="o", linewidth=2.2, color="#DC2626")
    _style_ax(ax2, "Monthly Cancellation Rate (%)")
    ax2.grid(axis="y", linestyle="--", alpha=0.35)

    ax3 = fig.add_subplot(gs[1, 0])
    ax3.bar(m_names, [m["Total_Flights"] / 1000.0 for m in months], color="#2563EB")
    _style_ax(ax3, "Monthly Scheduled Flight Volume (Thousands)")
    ax3.grid(axis="y", linestyle="--", alpha=0.35)

    ax4 = fig.add_subplot(gs[1, 1])
    c_rev = list(reversed(canc_reasons))
    ax4.barh([c["Cancellation_Reason"] for c in c_rev], [c["Cancelled_Count"] for c in c_rev], color="#B91C1C")
    _style_ax(ax4, "2024 Cancellation Causes Breakdown (96,315 Cancelled Flights)")
    for idx, c in enumerate(c_rev):
        ax4.text(c["Cancelled_Count"] + 700, idx, f"{c['Share_Pct']:.2f}% ({c['Cancelled_Count']:,})", va="center", fontsize=8.5)
    ax4.set_xlim(0, max(c["Cancelled_Count"] for c in c_rev) * 1.28)

    fig.savefig(out_dir / "page5_monthly_seasonal_trends.png", dpi=150)
    plt.close(fig)


def main():
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
    data = json.loads(RESULTS_PATH.read_text(encoding="utf-8"))
    build_page1(data, PREVIEW_DIR)
    build_page2(data, PREVIEW_DIR)
    build_page3(data, PREVIEW_DIR)
    build_page4(data, PREVIEW_DIR)
    build_page5(data, PREVIEW_DIR)
    print("Generated 5 dashboard preview images in", PREVIEW_DIR)


if __name__ == "__main__":
    main()
