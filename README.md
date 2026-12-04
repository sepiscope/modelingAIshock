# modelingAIshock

**An AI investment shock in a dynamic AD–AS model with a zero lower bound**

Sam Episcope · Honors Macroeconomics (ECON 2204), Fall 2026 · Final Project, Part 1

> **Status: proposal stage.** This repository states the plan. The model will be built only after the proposal is approved.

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
| ρ (natural real interest rate) | 1.2 | FOMC longer-run fed funds median (FRED: FEDTARMDLR) minus the 2% target |
| π\* (inflation target) | 2 | Federal Reserve target |
| Ȳ (natural output) | 100 | Textbook convention |
| υ (supply shock) | 0 | No supply shock in this study |
| ε (demand shock) | −4.9 | −3.9 reproduces the CBO output gap of −2.4% (2003 Q1) through the impact formula Y − Ȳ = ε / 1.625; one point larger to reflect AI-linked credit exposure (Fed Financial Stability Report, Nov. 2026) |

**Initial conditions:** long-run equilibrium in period −1: Y = 100, π = 2, i = 3.2, r = 1.2. The shock begins in period 0. Horizon: 30 periods.

## Scenarios

| Run | What changes |
|---|---|
| Baseline | ε = 0 in every period |
| Short shock | ε = −4.9 in periods 0–1 |
| Long shock | ε = −4.9 in periods 0–4 |
| Sensitivity: ρ = 2.0 | Long shock with Mankiw's textbook ρ |
| Sensitivity: no ZLB | Long shock with iₜ = i\*ₜ (rate may go negative) |

All other parameters and exogenous variables are identical across runs.

## Planned output

1. **Figure 1 – time paths.** Four panels: output gap, inflation, nominal rate (with i\* to show periods at the ZLB), real rate. Period on the x-axis, one line per run.
2. **Figure 2 – DAD–DAS path.** Output on the x-axis, inflation on the y-axis; each period's equilibrium connected in order, for the short and long scenarios.
3. **Table – run summary.** Cumulative output loss, lowest output gap, lowest inflation, periods at the ZLB, whether inflation falls below −ρ, and periods until output and inflation return to and stay within 0.1 of steady state.

## Tools

Python 3.12 with NumPy, pandas, Matplotlib, and pytest. Built with Claude Code; see the AI Use Note in the proposal.

## Planned layout

```
modelingAIshock/
├── README.md
├── requirements.txt
├── run_all.py           # regenerates every figure and table
├── src/
│   ├── params.py        # all parameters with sources
│   ├── model.py         # one-period solver and simulation
│   ├── scenarios.py     # baseline, short, long, sensitivity runs
│   └── plots.py         # Figures 1 and 2
├── tests/               # steady-state, impact-formula, and ZLB checks
├── output/
│   ├── figures/
│   └── tables/
└── docs/                # proposal and AI use note
```

## Reproducing (once built)

```bash
pip install -r requirements.txt
python run_all.py
```
