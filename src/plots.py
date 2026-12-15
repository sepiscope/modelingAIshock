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


def legend_label(name: str) -> str:
    """Run name as shown in a legend, with Greek letters and true minus signs."""
    return (name.replace("rho", r"$\rho$").replace("eps", r"$\varepsilon$")
            .replace("= -", "= \u2212"))


def shock_size_styles(results: dict) -> tuple[dict, dict]:
    """Colors by shock size, solid for the long shock and dashed for the short."""
    size_colors = {-4.9: "#d62728", -4.0: "#9467bd", -3.0: "#17becf"}
    colors, styles = {}, {}
    for name, (sc, _) in results.items():
        colors[name] = size_colors.get(sc.params.shock_size, "#333333")
        styles[name] = "-" if sc.shock_periods == (1, 5) else "--"
    return colors, styles

# The long-shock runs with a ZLB spiral without limit, so the main figure is
# drawn on a fixed scale and those lines run off the bottom of each panel.
ZOOM_LIMITS = {
    "gap": (-8, 2),
    "pi": (-8, 3),
    "i": (-4, 5),
    "r": (-2, 8),
}

PANELS = [
    ("gap", r"Output gap (Y $-$ $\bar{Y}$, % of natural output)"),
    ("pi", "Inflation (%)"),
    ("i", "Nominal interest rate (%)"),
    ("r", "Real interest rate (%)"),
]


def time_paths(results: dict, path: str, zoom: bool = True,
               colors: dict = COLORS, styles: dict = STYLES) -> None:
    fig, axes = plt.subplots(2, 2, figsize=(12, 8), sharex=True)
    for ax, (var, title) in zip(axes.flat, PANELS):
        for name, (sc, df) in results.items():
            color, style = colors[name], styles.get(name, "-")
            ax.plot(df["period"], df[var], style, color=color, label=legend_label(name), lw=1.8)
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
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


# Label the first few periods; the short shock's later points bunch together.
LABEL_THROUGH = {"Short shock": 3, "Long shock": 8}


def dad_das_path(results: dict, path: str, names=("Short shock", "Long shock"),
                 zoom: bool = True) -> None:
    fig, ax = plt.subplots(figsize=(8, 6))
    for name in names:
        sc, df = results[name]
        ax.plot(df["Y"], df["pi"], "-o", color=COLORS[name], label=legend_label(name), ms=4, lw=1.2)
        if zoom:  # at full scale the early points sit on top of each other
            for _, row in df[df["period"] <= LABEL_THROUGH.get(name, 8)].iterrows():
                ax.annotate(str(int(row["period"])), (row["Y"], row["pi"]),
                            textcoords="offset points", xytext=(4, 4), fontsize=7,
                            color=COLORS[name])
    p = results[names[0]][0].params
    ax.axvline(p.y_bar, color="black", lw=0.6)
    # Label the vertical line near the bottom (y in axes fractions).
    ax.text(p.y_bar, 0.02, rf"$\bar{{Y}} = {p.y_bar:g}$ ",
            transform=ax.get_xaxis_transform(), fontsize=8, ha="right")
    if zoom:
        # At full scale pi* = 2 and -rho = -1.4 are indistinguishable from 0,
        # so these two lines are drawn on the fixed-scale version only.
        ax.axhline(p.pi_target, color="black", lw=0.6, ls="--")
        ax.axhline(-p.rho, color="purple", lw=0.8, ls=":")
        ax.text(p.y_bar - 7.8, p.pi_target + 0.1, rf"$\pi^* = {p.pi_target:g}$", fontsize=8)
        ax.text(p.y_bar - 7.8, -p.rho + 0.1, r"$\pi = -\rho$" + f" (\u2212{p.rho:g})",
                fontsize=8, color="purple")
    if zoom:
        ax.set_xlim(p.y_bar - 8, p.y_bar + 2)
        ax.set_ylim(-8, 3)
    ax.set_xlabel("Output Y (natural level = 100)")
    ax.set_ylabel("Inflation (% per year)")
    ax.legend(loc="center right" if zoom else "upper left")
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
