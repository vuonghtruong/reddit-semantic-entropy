# Revised plotting scripts and figures

This folder contains the 9 December 2026 figure revision for *Circadian Modulation of Semantic Exploration in Social Media Language*.

`Figures/` provides Figures 1–7 and S1–S3 as 600-dpi PNG and PDF files at 175 mm width. `Figure_set_preview.pdf` combines the ten figures.

## Public aggregate data, 12 December 2026

The [source_data](source_data/README.md) folder now supplies thirteen aggregate
CSV tables containing entropy profiles, posting counts, sentiment/solar means,
daily DST phase estimates, five-day phase estimates and estimator checks.
The authors' aggregate tables are licensed under
[CC BY 4.0](source_data/LICENSE.md), to the extent the authors hold the relevant
rights. No raw Reddit text, post or author identifiers, author keys, per-post
scores or per-post embeddings/projections are included.

Install the plotting requirements and run the aggregate-only workflow:

```bash
python -m pip install -r requirements.txt
python code/reproduce_aggregate.py
```

This reproduces Figure 1B as a standalone panel, Figures 3, 5 and 7, and the
solar-correlation statistics for Figure 2E–H, writing to
`aggregate_reproduction/`. The saved monthly means also support replotting
the seasonal entropy and posting-volume heatmaps. The CSV files are unchanged
from the saved manuscript analyses; checksums and column names are recorded
in [MANIFEST.json](source_data/MANIFEST.json).

## Full figure workflow and remaining inputs

The original `python code/reproduce.py` expects the complete collaborator input
package. In addition to the public aggregates, it requires the unchanged map
assets, the date-hour DST heatmap table, the January per-post cluster projection,
the external emotion-profile digitizations, and conceptual-example inputs.
These are not included in this aggregate-only release. The fine-grained DST
table contains eight cells with fewer than five posts, including one single-post
cell, so that table is withheld publicly. Daily and five-day fitted phase
summaries remain available; the underlying manuscript analysis was not changed.

The public tables support reproduction from saved summaries. Recomputing
embeddings, individual entropy scores, shuffles, bootstrap distributions or
daily coefficient fits requires the original data and upstream analysis code;
this plotting release is not a full text-to-results package. Raw Reddit data
must be accessed through an authorized route under the applicable terms.
See the [data README](source_data/README.md) for the scope and limitations.

## Current figure layout

- Figure 2 shows separate sunrise–peak and sunset–trough correlations for all four countries. Each series is centered within its twelve-month profile, with extremum hours unwrapped around their circular mean. Country-specific axis limits display the within-country patterns.
- The UK sunrise–peak correlation is marked with one asterisk for nominal Pearson P = 0.035. None of the fourteen estimable comparisons passes FDR adjustment. The seasonal monthly observations make these exploratory descriptive associations.
- Figure 3 places sentiment heatmaps above the four correlation plots, with full heatmap outlines.
- Figure 4 places its three panels in one row.
- The daily and five-day DST plots retain the saved phase estimates and reliability rules. They do not establish a biological recovery time.
- Figure 5B is a count-ordered diagnostic of separately scored pools. Figure 6 displays clock-hour subsets of a fixed January projection.

The original manuscript and analysis scripts were written by the lead author. OpenAI Codex (GPT-6.1 Sol) assisted with code organization, additional checks, documentation and figure styling. The authors retain responsibility for verification and interpretation.
