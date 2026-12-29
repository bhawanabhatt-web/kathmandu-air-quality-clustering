"""Shared formatting for the research figures."""
from pathlib import Path

import matplotlib.pyplot as plt

FIGURES = Path(__file__).resolve().parents[2] / "reports" / "figures"
COLORS = {"pm25": "#006E72", "pm10": "#BC501D"}
LABELS = {"pm25": "PM2.5", "pm10": "PM10"}


def finish_figure(fig, name):
    FIGURES.mkdir(parents=True, exist_ok=True)
    for ax in fig.axes:
        ax.spines[["top", "right"]].set_visible(False)
        ax.set_axisbelow(True)
        ax.grid(axis="y", alpha=0.2)
    fig.tight_layout()
    fig.savefig(FIGURES / f"{name}.png", dpi=200, bbox_inches="tight")
    plt.show()
    plt.close(fig)
