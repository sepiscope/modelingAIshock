"""Summary table and the falsification checks from the proposal."""

import pandas as pd

from src.scenarios import Scenario

TOLERANCE = 0.1  # "within 0.1 of the steady state"


def recovery_period(df: pd.DataFrame, pi_target: float) -> int | None:
    """First period from which output and inflation stay within 0.1 of steady state.

    Returns None if that never happens within the simulated horizon.
    """
    inside = (df["gap"].abs() <= TOLERANCE) & ((df["pi"] - pi_target).abs() <= TOLERANCE)
    # Walk backwards from the last period while the economy is inside the band.
    settled_from = None
    for t, ok in zip(df["period"][::-1], inside[::-1]):
        if not ok:
            break
        settled_from = t
    return settled_from


def summarize(scenario: Scenario, df: pd.DataFrame) -> dict:
    p = scenario.params
    below = df["pi"] < -p.rho
    rec = recovery_period(df, p.pi_target)
    return {
        "Run": scenario.name,
        # Sum of output shortfalls (negative gaps only), in % of natural output.
        "Cumulative output loss": float(df["gap"].clip(upper=0).abs().sum()),
        "Lowest output gap": df["gap"].min(),
        "Lowest inflation": df["pi"].min(),
        "Periods at ZLB": int(df["at_zlb"].sum()),
        "Inflation below -rho?": f"yes (period {int(df.loc[below, 'period'].iloc[0])})" if below.any() else "no",
        "Back within 0.1 from period": "-" if scenario.shock_periods is None and rec == 0
        else (str(rec) if rec is not None else f"not by period {p.periods}"),
    }


def summary_table(results: dict) -> pd.DataFrame:
    return pd.DataFrame([summarize(sc, df) for sc, df in results.values()])


def falsification_checks(results: dict) -> list[tuple[str, bool, str]]:
    """Each check returns (description, theory confirmed?, detail)."""
    checks = []

    # Condition 1a: at each shock size, the long shock has a larger cumulative
    # output loss and a lower inflation trough than the short shock.
    pairs = [("Short shock", "Long shock")] + [
        (f"Short, eps = {size:.1f}", f"Long, eps = {size:.1f}") for size in (-4.0, -3.0)
    ]
    for short_name, long_name in pairs:
        if short_name not in results or long_name not in results:
            continue
        short, long_ = results[short_name][1], results[long_name][1]
        loss_s = -short["gap"].clip(upper=0).sum()
        loss_l = -long_["gap"].clip(upper=0).sum()
        trough_s, trough_l = short["pi"].min(), long_["pi"].min()
        checks.append((
            f"{long_name} vs {short_name}: larger cumulative output loss and lower inflation trough",
            bool(loss_l > loss_s and trough_l < trough_s),
            f"loss {loss_l:.2f} vs {loss_s:.2f}; trough {trough_l:.2f} vs {trough_s:.2f}",
        ))

    for name, (sc, df) in results.items():
        if sc.shock_end is None:
            continue
        rho = sc.params.rho

        # Condition 1b: in the first period after the shock, output is above its
        # natural level whenever inflation is above -rho.
        row = df.loc[df["period"] == sc.shock_end + 1].iloc[0]
        if row["pi"] > -rho:
            checks.append((
                f"{name}: output above natural level right after the shock (pi > -rho)",
                bool(row["gap"] > 0),
                f"period {int(row['period'])}: gap {row['gap']:.2f}, pi {row['pi']:.2f}",
            ))

        # Condition 2: after the shock, at the ZLB, output rises above natural
        # level (recovery) exactly when inflation is above -rho.
        post_zlb = df[(df["period"] > sc.shock_end) & df["at_zlb"]]
        if len(post_zlb):
            agree = ((post_zlb["gap"] > 0) == (post_zlb["pi"] > -rho)).all()
            checks.append((
                f"{name}: at the ZLB after the shock, recovery iff pi > -rho",
                bool(agree),
                f"{len(post_zlb)} post-shock ZLB periods checked",
            ))
    return checks
