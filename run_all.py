"""Regenerate every table and figure: python run_all.py"""

from pathlib import Path

from src.analysis import falsification_checks, summary_table
from src.model import simulate
from src.plots import dad_das_path, time_paths
from src.scenarios import SCENARIOS

OUT = Path(__file__).parent / "output"


def main() -> None:
    (OUT / "figures").mkdir(parents=True, exist_ok=True)
    (OUT / "tables").mkdir(parents=True, exist_ok=True)

    results = {}
    for sc in SCENARIOS:
        df = simulate(sc.params, sc.eps_path(), zlb=sc.zlb)
        results[sc.name] = (sc, df)
        slug = sc.name.lower().replace(",", "").replace(" = ", "").replace(" ", "_").replace(".", "")
        df.round(4).to_csv(OUT / "tables" / f"path_{slug}.csv", index=False)

    table = summary_table(results)
    table.round(2).to_csv(OUT / "tables" / "summary.csv", index=False)

    time_paths(results, OUT / "figures" / "fig1_time_paths.png", zoom=True)
    time_paths(results, OUT / "figures" / "fig1_time_paths_full_scale.png", zoom=False)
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
    print(f"\nWrote figures and tables to {OUT}")


if __name__ == "__main__":
    main()
