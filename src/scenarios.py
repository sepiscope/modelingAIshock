"""The baseline, the two shock scenarios, and the two sensitivity runs."""

from dataclasses import dataclass

from src.params import BASE, Params, with_changes

SHORT_SHOCK = (1, 2)  # periods 1-2: length of the dot-com investment decline
LONG_SHOCK = (1, 5)   # periods 1-5: Mankiw's experiment


@dataclass(frozen=True)
class Scenario:
    name: str
    params: Params
    shock_periods: tuple | None  # (first, last) period with eps = shock_size, or None
    zlb: bool = True

    def eps_path(self) -> list[float]:
        path = [0.0] * self.params.periods
        if self.shock_periods is not None:
            first, last = self.shock_periods
            for t in range(first, last + 1):
                path[t - 1] = self.params.shock_size
        return path

    @property
    def shock_end(self) -> int | None:
        return None if self.shock_periods is None else self.shock_periods[1]


SCENARIOS = [
    Scenario("Baseline", BASE, None),
    Scenario("Short shock", BASE, SHORT_SHOCK),
    Scenario("Long shock", BASE, LONG_SHOCK),
    Scenario("Long, rho = 2.0", with_changes(rho=2.0), LONG_SHOCK),
    Scenario("Long, no ZLB", BASE, LONG_SHOCK, zlb=False),
]
