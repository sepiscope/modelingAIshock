"""Regenerate every table and figure: python run_all.py"""

from pathlib import Path

import pandas as pd

from src.analysis import falsification_checks, summary_table
from src.model import simulate
from src.plots import dad_das_path, shock_size_styles, time_paths
from src.scenarios import SCENARIOS, SHOCK_SIZE_SCENARIOS
from src.threshold import threshold_table

OUT = Path(__file__).parent / "output"


def main() -> None:
    (OUT / "figures").mkdir(parents=True, exist_ok=True)
    (OUT / "tables").mkdir(parents=True, exist_ok=True)

    results = {}
    for sc in SCENARIOS + SHOCK_SIZE_SCENARIOS:
        df = simulate(sc.params, sc.eps_path(), zlb=sc.zlb)
        results[sc.name] = (sc, df)
        slug = sc.name.lower().replace(",", "").replace(" = ", "").replace(" ", "_").replace(".", "")
        df.round(4).to_csv(OUT / "tables" / f"path_{slug}.csv", index=False)

    table = summary_table(results)
    table.round(2).to_csv(OUT / "tables" / "summary.csv", index=False)

    main_runs = {sc.name: results[sc.name] for sc in SCENARIOS}
    time_paths(main_runs, OUT / "figures" / "fig1_time_paths.png", zoom=True)
    time_paths(main_runs, OUT / "figures" / "fig1_time_paths_full_scale.png", zoom=False)

    # Shock-size comparison: the main short and long runs (eps = -4.9) next to
    # the same runs with eps = -4.0 and -3.0.
    size_runs = {"Short, eps = -4.9": results["Short shock"], "Long, eps = -4.9": results["Long shock"]}
    size_runs.update({sc.name: results[sc.name] for sc in SHOCK_SIZE_SCENARIOS})
    colors, styles = shock_size_styles(size_runs)
    time_paths(size_runs, OUT / "figures" / "fig3_shock_size_time_paths.png", zoom=True,
               colors=colors, styles=styles)
    dad_das_path(results, OUT / "figures" / "fig2_dad_das_path.png")
    dad_das_path(results, OUT / "figures" / "fig2_dad_das_path_full_scale.png", zoom=False)

    print("Table. Run summary\n")
    print(table.round(2).to_string(index=False))
    print("\nFalsification checks (True = model agrees with the theory)\n")
    lines = []
    for desc, ok, detail in falsification_checks(results):
        line = f"[{'AGREES' if ok else 'DISAGREES'}] {desc} -- {detail}"
        print(line)
        lines.append(line)
    (OUT / "tables" / "falsification_checks.txt").write_text("\n".join(lines) + "\n")
    # Largest shock rate cuts alone can absorb, by shock length (ZLB on).
    thresholds = pd.DataFrame(threshold_table())
    thresholds.round(3).to_csv(OUT / "tables" / "threshold_shock.csv", index=False)
    print("\nThreshold shock: any eps more negative than this spirals\n")
    print(thresholds.round(3).to_string(index=False))

    print(f"\nWrote figures and tables to {OUT}")


if __name__ == "__main__":
    main()
