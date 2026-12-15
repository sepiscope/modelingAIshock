"""Find the largest shock that rate cuts alone can absorb without a spiral.

Why the test below is the right one: once the shock ends and the ZLB binds,
DAD is gap = alpha*(pi + rho), and solving it with DAS gives
    pi_t + rho = (pi_{t-1} + rho) / (1 - alpha*phi).
So the distance of inflation from -rho grows by 1/(1 - alpha*phi) each
period without changing sign. If inflation in the last shock period is below
-rho, the economy spirals; if it is above, it recovers. The threshold shock is
the eps that leaves inflation exactly at -rho in the last shock period.
"""

from dataclasses import replace

from src.model import simulate
from src.params import BASE, with_changes
from src.scenarios import Scenario


def spirals(sc: Scenario, eps: float) -> bool:
    """True if inflation is below -rho in the last period of the shock."""
    p = replace(sc.params, shock_size=eps)
    df = simulate(p, Scenario(sc.name, p, sc.shock_periods).eps_path(), zlb=sc.zlb)
    return df.loc[df["period"] == sc.shock_end, "pi"].iloc[0] < -p.rho


def threshold_shock(sc: Scenario, low: float = -20.0, tol: float = 1e-6) -> float | None:
    """Smallest-magnitude eps (negative) at which this scenario spirals.

    Bisection between eps = 0 (never spirals) and `low`. Returns None if even
    eps = low does not spiral.
    """
    if not spirals(sc, low):
        return None
    no, yes = 0.0, low
    while no - yes > tol:
        mid = (no + yes) / 2
        if spirals(sc, mid):
            yes = mid
        else:
            no = mid
    return (no + yes) / 2


def threshold_table(lengths=range(1, 6), rhos=(BASE.rho, 2.0)) -> list[dict]:
    """Threshold shock for shocks lasting 1..5 periods, with the ZLB on."""
    rows = []
    for n in lengths:
        row = {"Shock length (periods)": n}
        for rho in rhos:
            sc = Scenario("threshold", with_changes(rho=rho), (1, n))
            row[f"Threshold eps (rho = {rho:g})"] = threshold_shock(sc)
        rows.append(row)
    return rows
