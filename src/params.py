"""Model parameters (Table 1 of the proposal).

Every value has its source next to it. Change a value here and rerun
`python run_all.py` to see its effect on every figure and table.
"""

from dataclasses import dataclass, replace


@dataclass(frozen=True)
class Params:
    # Demand's responsiveness to the real rate (% of Ybar per pp of r).
    # Source: Mankiw, Ch. 17 slides, baseline simulation (slide 45).
    alpha: float = 1.0

    # Inflation's responsiveness to the output gap (pp of inflation per 1% gap).
    # Source: Mankiw, Ch. 17 slide 45.
    phi: float = 0.25

    # Taylor-rule weight on the inflation gap. Source: Mankiw, Ch. 17 slide 45.
    theta_pi: float = 0.5

    # Taylor-rule weight on the output gap. Source: Mankiw, Ch. 17 slide 45.
    theta_y: float = 0.5

    # Natural real interest rate (% per year).
    # Source: FRED FEDTARMDLR longer-run median fed funds rate (3.4, Dec. 9, 2026
    # update) minus the 2% inflation target. Sensitivity run uses 2.0 (Mankiw).
    rho: float = 1.4

    # Central bank inflation target (% per year). Source: Mankiw, Ch. 17 slide 45.
    pi_target: float = 2.0

    # Natural level of output: a normalization, so Y - Ybar is the output gap
    # in percent of natural output. Source: Mankiw, Ch. 17 slide 45.
    y_bar: float = 100.0

    # Size of the demand shock in shock periods (% of output).
    # Dot-com output gap of -2.4% (CBO, 2003 Q1) x 1.625 = -3.9, then 1 point
    # more for AI-debt spillover (Fed Financial Stability Report, Nov. 2026).
    shock_size: float = -4.9

    # Number of periods simulated after the starting steady state (period 0).
    periods: int = 30

    # Steady-state nominal rate implied by the parameters: i = pi* + rho.
    @property
    def i_steady(self) -> float:
        return self.pi_target + self.rho


BASE = Params()


def with_changes(**changes) -> Params:
    """Return a copy of the baseline parameters with some values changed."""
    return replace(BASE, **changes)
