"""Dynamic AD-AS model with a zero lower bound (Mankiw Ch. 17).

The six equations (proposal numbering):
  1. Demand:       Y_t = Ybar - alpha*(r_t - rho) + eps_t
  2. Fisher:       r_t = i_t - E_t[pi_{t+1}]
  3. Phillips:     pi_t = E_{t-1}[pi_t] + phi*(Y_t - Ybar) + ups_t
  4. Expectations: E_t[pi_{t+1}] = pi_t
  5. Taylor rule:  i*_t = pi_t + rho + theta_pi*(pi_t - pi*) + theta_y*(Y_t - Ybar)
  6. ZLB:          i_t = max(0, i*_t)

Each period, pi_t and Y_t are determined together, so each period is solved
as two linear equations (DAD and DAS) in two unknowns. There are two cases:

  Taylor rule active (i*_t >= 0):
    DAD: gap = -A*(pi - pi*) + B*eps,  with A = alpha*theta_pi/(1+alpha*theta_y),
                                            B = 1/(1+alpha*theta_y)
    DAS: pi  = pi_prev + phi*gap + ups
    => gap = (B*eps - A*(pi_prev + ups - pi*)) / (1 + A*phi)

  At the ZLB (i_t = 0, so r_t = -pi_t):
    DAD: gap = alpha*(pi + rho) + eps
    DAS: pi  = pi_prev + phi*gap + ups
    => pi = (pi_prev + phi*(alpha*rho + eps) + ups) / (1 - alpha*phi)

The model first tries the Taylor-rule case. If that gives i* < 0 (and the
ZLB is switched on), it uses the ZLB case instead. Because alpha*phi < 1,
exactly one of the two cases is consistent each period, so the answer is
unique.
"""

import pandas as pd

from src.params import Params


def solve_period(pi_prev: float, eps: float, ups: float, p: Params, zlb: bool = True) -> dict:
    """Solve one period given last period's inflation and this period's shocks."""
    A = p.alpha * p.theta_pi / (1 + p.alpha * p.theta_y)  # DAD slope term
    B = 1 / (1 + p.alpha * p.theta_y)                     # DAD shock multiplier

    # Case 1: Taylor rule active.
    gap = (B * eps - A * (pi_prev + ups - p.pi_target)) / (1 + A * p.phi)
    pi = pi_prev + p.phi * gap + ups
    i_star = pi + p.rho + p.theta_pi * (pi - p.pi_target) + p.theta_y * gap
    at_zlb = False

    # Case 2: the prescribed rate is negative, so the ZLB binds.
    if zlb and i_star < 0:
        if p.alpha * p.phi >= 1:
            raise ValueError("alpha*phi must be below 1 for a unique ZLB solution")
        pi = (pi_prev + p.phi * (p.alpha * p.rho + eps) + ups) / (1 - p.alpha * p.phi)
        gap = p.alpha * (pi + p.rho) + eps
        i_star = pi + p.rho + p.theta_pi * (pi - p.pi_target) + p.theta_y * gap  # eq. 5
        at_zlb = True

    i = max(0.0, i_star) if zlb else i_star  # eq. 6
    expected_pi = pi                         # eq. 4
    r = i - expected_pi                      # eq. 2

    return {
        "Y": p.y_bar + gap,
        "gap": gap,
        "pi": pi,
        "i_star": i_star,
        "i": i,
        "r": r,
        "expected_pi": expected_pi,
        "at_zlb": at_zlb,
    }


def steady_state(p: Params) -> dict:
    """Long-run equilibrium: output at Ybar, inflation at target, r = rho."""
    return {
        "Y": p.y_bar,
        "gap": 0.0,
        "pi": p.pi_target,
        "i_star": p.i_steady,
        "i": p.i_steady,
        "r": p.rho,
        "expected_pi": p.pi_target,
        "at_zlb": False,
    }


def simulate(p: Params, eps_path, ups_path=None, zlb: bool = True) -> pd.DataFrame:
    """Simulate periods 0..p.periods.

    Period 0 is the steady state. eps_path and ups_path give the shocks for
    periods 1..p.periods (length p.periods).
    """
    if ups_path is None:
        ups_path = [0.0] * p.periods
    if len(eps_path) != p.periods or len(ups_path) != p.periods:
        raise ValueError("shock paths must have one value per simulated period")

    rows = [{"period": 0, "eps": 0.0, "ups": 0.0, **steady_state(p)}]
    pi_prev = p.pi_target
    for t in range(1, p.periods + 1):
        eps, ups = eps_path[t - 1], ups_path[t - 1]
        result = solve_period(pi_prev, eps, ups, p, zlb)
        rows.append({"period": t, "eps": eps, "ups": ups, **result})
        pi_prev = result["pi"]
    return pd.DataFrame(rows)
