# modelingAIshock

**An AI investment shock in a dynamic AD–AS model with a zero lower bound**

Sam Episcope · Honors Macroeconomics (ECON 2204), Fall 2026 · Final Project

## Policy question

What happens if AI investment in the U.S. economy declines rapidly and significantly because of stricter policies governing its buildout, and can the Federal Reserve cushion the downturn with interest rate cuts alone?

## Model

Dynamic Aggregate Demand / Dynamic Aggregate Supply (Mankiw, Ch. 17), with a zero lower bound (ZLB) on the nominal interest rate.

| # | Equation | |
|---|---|---|
| 1 | Yₜ = Ȳₜ − α(rₜ − ρ) + εₜ | Demand for goods and services |
| 2 | rₜ = iₜ − Eₜ[πₜ₊₁] | Fisher equation |
| 3 | πₜ = Eₜ₋₁[πₜ] + φ(Yₜ − Ȳₜ) + υₜ | Phillips curve |
| 4 | Eₜ[πₜ₊₁] = πₜ | Adaptive expectations |
| 5 | i\*ₜ = πₜ + ρ + θπ(πₜ − π\*) + θY(Yₜ − Ȳₜ) | Taylor rule (prescribed rate) |
| 6 | iₜ = max(0, i\*ₜ) | Zero lower bound |

Combined:

- **DAD, Taylor rule active:** Yₜ = Ȳₜ − [αθπ / (1 + αθY)](πₜ − π\*) + [1 / (1 + αθY)]εₜ
- **DAD, at the ZLB:** Yₜ = Ȳₜ + α(πₜ + ρ) + εₜ
- **DAS:** πₜ = πₜ₋₁ + φ(Yₜ − Ȳₜ) + υₜ

The model solves each period for output Y, inflation π, the real rate r, the nominal rate i, the prescribed rate i\*, and expected inflation Eₜ[πₜ₊₁]. Exogenous: π\*, ε, υ, Ȳ.

## Parameters

| Parameter | Value | Source / reason |
|---|---|---|
| α (demand response to the real rate) | 1 | Mankiw Ch. 17 baseline simulation |
| φ (Phillips curve slope) | 0.25 | Mankiw Ch. 17 baseline simulation |
| θπ (Taylor weight on inflation) | 0.5 | Taylor rule textbook convention |
| θY (Taylor weight on output gap) | 0.5 | Taylor rule textbook convention |
| ρ (natural real interest rate) | 1.4 | FOMC longer-run fed funds median (FRED: FEDTARMDLR, 3.4 as of the Dec. 9, 2026 update) minus the 2% target. Was 1.2 in the proposal. |
| π\* (inflation target) | 2 | Federal Reserve target |
| Ȳ (natural output) | 100 | Textbook convention |
| υ (supply shock) | 0 | No supply shock in this study |
| ε (demand shock) | −4.9 | −3.9 reproduces the CBO output gap of −2.4% (2003 Q1) through the impact formula Y − Ȳ = ε / 1.625; one point larger to reflect AI-linked credit exposure (Fed Financial Stability Report, Nov. 2026) |

**Initial conditions:** long-run equilibrium in period 0: Y = 100, π = 2, i = 3.4, r = 1.4. The shock begins in period 1. Periods 1–30 are simulated.

## Scenarios

| Run | What changes |
|---|---|
| Baseline | ε = 0 in every period |
| Short shock | ε = −4.9 in periods 1–2 (length of the dot-com investment decline) |
| Long shock | ε = −4.9 in periods 1–5 (Mankiw's experiment) |
| Sensitivity: ρ = 2.0 | Long shock with Mankiw's textbook ρ |
| Sensitivity: no ZLB | Long shock with iₜ = i\*ₜ (rate may go negative) |
| Sensitivity: shock size | Short and long shocks rerun with ε = −4.0 and ε = −3.0 |
| Threshold search | For shocks lasting 1–5 periods, the smallest ε at which the economy spirals (`src/threshold.py`) |

All other parameters and exogenous variables are identical across runs.

## Planned output

1. **Figure 1 – time paths.** Four panels: output gap, inflation, nominal rate (with i\* to show periods at the ZLB), real rate. Period on the x-axis, one line per run.
2. **Figure 2 – DAD–DAS path.** Output on the x-axis, inflation on the y-axis; each period's equilibrium connected in order, for the short and long scenarios.
3. **Table – run summary.** Cumulative output loss (sum of negative output gaps), lowest output gap, lowest inflation, periods at the ZLB, whether inflation falls below −ρ, and periods until output and inflation return to and stay within 0.1 of steady state.

## Files

```
modelingAIshock/
├── README.md
├── requirements.txt
├── run_all.py           # regenerates every figure and table
├── src/
│   ├── params.py        # all parameters with sources (Table 1)
│   ├── model.py         # one-period solver (both regimes) and simulation
│   ├── scenarios.py     # baseline, short, long, and sensitivity runs
│   ├── analysis.py      # run-summary table and falsification checks
│   ├── threshold.py     # largest shock rate cuts alone can absorb
│   └── plots.py         # Figures 1 and 2
├── tests/test_model.py  # checks every period against all six equations
└── output/
    ├── figures/         # fig1_time_paths(.png, _full_scale.png), fig2_dad_das_path(.png, _full_scale.png), fig3_shock_size_time_paths.png
    └── tables/          # summary.csv, falsification_checks.txt, threshold_shock.csv, one path_*.csv per run
```

## How the model is solved

Each period, inflation and output are determined together. The solver first uses the Taylor-rule DAD curve with DAS. If the prescribed rate i\* comes out negative, it re-solves with the ZLB DAD curve (i = 0). Because αφ < 1, exactly one of the two cases holds, so each period has a unique equilibrium.

## Reproducing

Python 3.12 or later.

```bash
pip install -r requirements.txt
```

```bash
python run_all.py
```

```bash
python -m pytest
```

To try a different parameter, change its value in `src/params.py` and rerun `python run_all.py`.

## Tools

Python with NumPy, pandas, Matplotlib, and pytest. Built with Claude Code; see the AI Use Note in the proposal.
