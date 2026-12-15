"""Checks that the code does what the equations say. Run with: pytest"""

import pytest

from src.model import simulate
from src.params import BASE, with_changes
from src.scenarios import SCENARIOS


def run(name):
    sc = next(s for s in SCENARIOS if s.name == name)
    return sc, simulate(sc.params, sc.eps_path(), zlb=sc.zlb)


def test_baseline_stays_at_steady_state():
    _, df = run("Baseline")
    assert (df["gap"].abs() < 1e-12).all()
    assert (df["pi"] - BASE.pi_target).abs().max() < 1e-12
    assert (df["i"] - BASE.i_steady).abs().max() < 1e-12
    assert (df["r"] - BASE.rho).abs().max() < 1e-12


def test_first_period_gap_is_eps_over_1_625():
    _, df = run("Long shock")
    first = df.loc[df["period"] == 1].iloc[0]
    assert not first["at_zlb"]
    assert first["gap"] == pytest.approx(BASE.shock_size / 1.625)


@pytest.mark.parametrize("name", [s.name for s in SCENARIOS if s.zlb])
def test_nominal_rate_never_negative_with_zlb(name):
    _, df = run(name)
    assert (df["i"] >= 0).all()


@pytest.mark.parametrize("name", [s.name for s in SCENARIOS])
def test_every_period_satisfies_all_six_equations(name):
    sc, df = run(name)
    p = sc.params
    pi_prev = df["pi"].shift(1).fillna(p.pi_target)
    tol = 1e-8 * (1 + df["pi"].abs())
    # 1. Demand
    assert ((df["Y"] - (p.y_bar - p.alpha * (df["r"] - p.rho) + df["eps"])).abs() < tol).all()
    # 2. Fisher
    assert ((df["r"] - (df["i"] - df["expected_pi"])).abs() < tol).all()
    # 3. Phillips, with 4. adaptive expectations (E_{t-1}[pi_t] = pi_{t-1})
    assert ((df["pi"] - (pi_prev + p.phi * df["gap"] + df["ups"])).abs() < tol).all()
    assert (df["expected_pi"] == df["pi"]).all()
    # 5. Taylor rule
    i_star = df["pi"] + p.rho + p.theta_pi * (df["pi"] - p.pi_target) + p.theta_y * df["gap"]
    assert ((df["i_star"] - i_star).abs() < tol).all()
    # 6. ZLB (or no floor in the no-ZLB run)
    expected_i = i_star.clip(lower=0) if sc.zlb else i_star
    assert ((df["i"] - expected_i).abs() < tol).all()


def test_no_zlb_run_matches_textbook_dad_curve():
    _, df = run("Long, no ZLB")
    a, tp, ty = BASE.alpha, BASE.theta_pi, BASE.theta_y
    dad = -(a * tp / (1 + a * ty)) * (df["pi"] - BASE.pi_target) + df["eps"] / (1 + a * ty)
    assert (df["gap"] - dad).abs().max() < 1e-10


def test_zlb_regime_is_used_only_when_taylor_rate_is_negative():
    _, df = run("Long shock")
    assert (df.loc[df["at_zlb"], "i_star"] < 0).all()
    assert (df.loc[~df["at_zlb"], "i_star"] >= 0).all()


def test_raising_rho_changes_steady_state_rate():
    assert with_changes(rho=2.0).i_steady == pytest.approx(4.0)


@pytest.mark.parametrize("offset, should_spiral", [(0.05, False), (-0.05, True)])
def test_threshold_separates_recovery_from_spiral(offset, should_spiral):
    from src.scenarios import Scenario
    from src.threshold import threshold_shock

    sc = next(s for s in SCENARIOS if s.name == "Long shock")
    eps = threshold_shock(sc) + offset
    # Run long enough for a near-threshold path to show which way it goes.
    p = with_changes(shock_size=eps, periods=200)
    df = simulate(p, Scenario("t", p, sc.shock_periods).eps_path())
    assert (df["pi"].iloc[-1] < -p.rho) == should_spiral
