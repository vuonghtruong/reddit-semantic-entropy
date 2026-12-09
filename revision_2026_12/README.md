# Revised plotting scripts and figures

This folder contains the 9 December 2026 figure revision for *Circadian Modulation of Semantic Exploration in Social Media Language*.

`Figures/` provides Figures 1–7 and S1–S3 as 600-dpi PNG and PDF files at 175 mm width. `Figure_set_preview.pdf` combines the ten figures.

## Run the scripts with the shared input package

The plotting scripts require the prepared inputs from the collaborator data package. Place its `source_data/` and `source_assets/` folders alongside `code/` in this directory. The expected structure is

```text
revision_2026_12/
  code/
  source_data/
    core/
    dst/
    empirical_clusters/
    estimator_checks/
  source_assets/
  requirements.txt
```

The input package can be requested from the authors. It contains the saved aggregate plotting tables, fixed two-dimensional cluster projection and map assets. With these inputs in place, run

```bash
python -m pip install -r requirements.txt
python code/reproduce.py
```

Outputs are written to `Figures/`, `solar_analysis/` and `plot_audits/`. This is the aggregate-to-figure workflow. Upstream text-to-score calculation additionally requires the original submission text, model and score-generation workflow.

## Current figure layout

- Figure 2 shows separate sunrise–peak and sunset–trough correlations for all four countries. Each series is centered within its twelve-month profile, with extremum hours unwrapped around their circular mean. Country-specific axis limits display the within-country patterns.
- The UK sunrise–peak correlation is marked with one asterisk for nominal Pearson P = 0.035. None of the fourteen estimable comparisons passes FDR adjustment. The seasonal monthly observations make these exploratory descriptive associations.
- Figure 3 places sentiment heatmaps above the four correlation plots, with full heatmap outlines.
- Figure 4 places its three panels in one row.
- The daily and five-day DST plots retain the saved phase estimates and reliability rules. They do not establish a biological recovery time.
- Figure 5B is a count-ordered diagnostic of separately scored pools. Figure 6 displays clock-hour subsets of a fixed January projection.

The original manuscript and analysis scripts were written by the lead author. OpenAI Codex (GPT-6.1 Sol) assisted with code organization, additional checks, documentation and figure styling. The authors retain responsibility for verification and interpretation.
