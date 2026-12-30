"""Shared formatting for the research figures."""
from pathlib import Path
import xml.etree.ElementTree as ET

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.collections import LineCollection, PolyCollection

FIGURES = Path(__file__).resolve().parents[2] / "reports" / "figures"
COLORS = {"pm25": "#006E72", "pm10": "#BC501D"}
LABELS = {"pm25": "PM2.5", "pm10": "PM10"}


def site_map(path, lon, lat):
    osm = ET.parse(path).getroot()
    scale = np.array([111320 * np.cos(np.radians(lat)), 111320])
    nodes = {n.get("id"): (np.array([float(n.get("lon")), float(n.get("lat"))])
                           - [lon, lat]) * scale for n in osm.findall("node")}
    buildings, roads, green = [], [], []
    for way in osm.findall("way"):
        tags = {t.get("k"): t.get("v") for t in way.findall("tag")}
        points = [nodes[n.get("ref")] for n in way.findall("nd")]
        if "highway" in tags:
            roads.append(points)
        elif "building" in tags:
            buildings.append(points)
        elif tags.get("landuse") in {"forest", "grass", "meadow"}:
            green.append(points)

    fig, ax = plt.subplots(figsize=(7, 6))
    ax.add_collection(PolyCollection(green, color="#bcd9b9", label="Green land use"))
    ax.add_collection(PolyCollection(buildings, color="#c3cbd4", label="Buildings"))
    ax.add_collection(LineCollection(roads, colors="#526579", linewidths=.75, label="Roads and paths"))
    ax.scatter(0, 0, s=110, color="#bc501d", edgecolor="white", zorder=4, label="Station 2848864")
    ax.set(xlim=(-450, 450), ylim=(-450, 450), aspect="equal",
           title="Dabali, Handigaun · Kathmandu Valley", xlabel="Approximate metres east",
           ylabel="Approximate metres north")
    ax.legend(loc="upper right", fontsize=8, framealpha=.95)
    fig.text(.99, .01, "© OpenStreetMap contributors · openstreetmap.org/copyright",
             ha="right", fontsize=8)
    fig.tight_layout(rect=(0, .04, 1, 1))
    return fig


def finish_figure(fig, name):
    FIGURES.mkdir(parents=True, exist_ok=True)
    for ax in fig.axes:
        if ax.name != "rectilinear" or ax.get_label() == "<colorbar>":
            continue
        ax.spines[["top", "right"]].set_visible(False)
        ax.set_axisbelow(True)
        if not ax.images:
            ax.grid(axis="y", alpha=0.2)
    if not fig.get_layout_engine():
        fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(FIGURES / f"{name}.{ext}", dpi=300, bbox_inches="tight")
    plt.show()
    plt.close(fig)
