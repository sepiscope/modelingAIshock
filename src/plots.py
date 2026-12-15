"""Figure 1 (time paths) and Figure 2 (DAD-DAS path)."""

import matplotlib

matplotlib.use("Agg")  # write files without needing a screen
import matplotlib.pyplot as plt

COLORS = {
    "Baseline": "#888888",
    "Short shock": "#1f77b4",
    "Long shock": "#d62728",
    "Long, rho = 2.0": "#ff7f0e",
    "Long, no ZLB": "#2ca02c",
}
STYLES = {"Baseline": ":", "Long, rho = 2.0": "--", "Long, no ZLB": "-."}

# The long-shock runs with a ZLB spiral without limit, so the main figure is
# drawn on a fixed scale and those lines run off the bottom of each panel.
ZOOM_LIMITS = {
    "gap": (-8, 2),
    "pi": (-8, 3),
    "i": (-4, 5),
    "r": (-2, 8),
}

PANELS = [
    ("gap", "Output gap (Y - Ybar, % of natural output)"),
    ("pi", "Inflation (%)"),
    ("i", "Nominal interest rate (%)"),
    ("r", "Real interest rate (%)"),
]


def time_paths(results: dict, path: str, zoom: bool = True) -> None:
    fig, axes = plt.subplots(2, 2, figsize=(12, 8), sharex=True)
    for ax, (var, title) in zip(axes.flat, PANELS):
        for name, (sc, df) in results.items():
            color, style = COLORS[name], STYLES.get(name, "-")
            ax.plot(df["period"], df[var], style, color=color, label=name, lw=1.8)
            if var == "i" and name != "Baseline":
                # Dotted: the rate the Taylor rule prescribes (i*). Where it
                # sits below the solid line, the ZLB is binding.
                ax.plot(df["period"], df["i_star"], ":", color=color, lw=1)
        ax.axhline(0, color="black", lw=0.6)
        ax.set_title(title, fontsize=10)
        ax.grid(alpha=0.3)
        if zoom:
            ax.set_ylim(*ZOOM_LIMITS[var])
    for ax in axes[1]:
        ax.set_xlabel("Period")
    axes[0, 0].legend(fontsize=8, loc="lower right")
    axes[1, 0].text(0.02, 0.04, "dotted lines: Taylor-rule prescribed rate i*",
                    transform=axes[1, 0].transAxes, fontsize=8)
    note = (" (fixed scale: long-shock runs with a ZLB fall off the bottom; "
            "see full-scale version)") if zoom else " (full scale)"
    fig.suptitle("Figure 1. Time paths after an AI investment shock" + note, fontsize=11)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


# Label the first few periods; the short shock's later points bunch together.
LABEL_THROUGH = {"Short shock": 3, "Long shock": 8}


def dad_das_path(results: dict, path: str, names=("Short shock", "Long shock")) -> None:
    fig, ax = plt.subplots(figsize=(8, 6))
    for name in names:
        sc, df = results[name]
        ax.plot(df["Y"], df["pi"], "-o", color=COLORS[name], label=name, ms=4, lw=1.2)
        for _, row in df[df["period"] <= LABEL_THROUGH.get(name, 8)].iterrows():
            ax.annotate(str(int(row["period"])), (row["Y"], row["pi"]),
                        textcoords="offset points", xytext=(4, 4), fontsize=7,
                        color=COLORS[name])
    p = results[names[0]][0].params
    ax.axvline(p.y_bar, color="black", lw=0.6)
    ax.axhline(p.pi_target, color="black", lw=0.6, ls="--")
    ax.axhline(-p.rho, color="purple", lw=0.8, ls=":")
    ax.text(p.y_bar - 7.8, -p.rho + 0.15, "pi = -rho: below this at the ZLB, the economy spirals",
            fontsize=8, color="purple")
    ax.set_xlim(p.y_bar - 8, p.y_bar + 2)
    ax.set_ylim(-8, 3)
    ax.set_xlabel("Output Y (natural level = 100)")
    ax.set_ylabel("Inflation (%)")
    ax.set_title("Figure 2. DAD-DAS equilibrium path, period by period\n"
                 "(numbers are periods; the long shock continues off the bottom-left)",
                 fontsize=11)
    ax.legend()
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
