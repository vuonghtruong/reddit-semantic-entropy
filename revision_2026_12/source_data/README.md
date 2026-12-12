# Public aggregate data

These are the unchanged aggregate inputs and fitted results used in the
manuscript's revised entropy analyses and plotting workflow. They summarize
the US, India, UK and Canada. The CSV files contain no submission text, post
IDs, author IDs, author keys, exact post timestamps, per-post scores, or
per-post embeddings. `MANIFEST.json` lists every table's columns, row count,
size and SHA256 checksum. `LICENSE.md` specifies CC BY 4.0 for the authors'
aggregate tables, to the extent the authors hold the relevant rights.

## Files and measurement conventions

| File | Meaning and use |
| --- | --- |
| `core/local_hour.csv` | Four countries × 24 hours. Equal-date annual means of fixed-reference local semantic entropy, conditional block-bootstrap bounds and post counts. Figure 1B. |
| `core/local_month_hour.csv` | Country × month × civil hour means of local semantic entropy and sentiment, standard errors and posting counts. Monthly means are post-weighted. Figures 2A–H and 3. |
| `core/global_month_hour.csv` | Country × civil month × hour global scores averaged over twenty samples of 128 posts; `n_posts` is the available pool size, not 128 or 20 × 128. Figures 5A and S3. |
| `core/legacy_global_month_hour.csv` | Original all-post pool scores and counts, retained only for the count-ordered diagnostic in Figure 5B. This is a different construction and cohort from the annual fixed-reference analysis. |
| `core/sun_month.csv` | Monthly mean sunrise/sunset times in civil hours and city SDs. No city-level coordinates. Figures 2 and 3. |
| `core/uk_sentiment_hour.csv` | The 24-hour UK entropy/sentiment comparison profile. Figure 4 additionally needs the separately sourced emotion-profile digitizations. |
| `dst/dst_daily_phase.csv` | Independent daily phase estimates, baseline-relative displacements, uncertainty bounds and weak-fit flags. Figure 2I–N. |
| `estimator_checks/annual_global_hourly.csv` | Balanced global means and subsample/shuffle spreads. Figure 7A–D. |
| `estimator_checks/annual_legacy_KL_hourly.csv` | Within-pool local estimator diagnostics and observed-minus-shuffled hourly profiles. Figure 7E–H. |
| `estimator_checks/five_day_phase.csv` | Exploratory five-day coefficient-pooled phases, displacements and conditional uncertainty ranges. Figure 7I–L uses the non-overlapping scheme; do not mix schemes. |
| `estimator_checks/Table_1_corrected_local.csv` | Primary country-level local cosinor estimates, cohort counts and permutation results. |
| `estimator_checks/Table_2_corrected_global.csv` | Balanced global cosinor and sensitivity results. |
| `estimator_checks/Table_exploratory_legacy_KL.csv` | Exploratory within-pool local estimator cosinor and shuffle results. |

`country` and `loc_country` name the country; `hour`, `local_hour` and
`local_hour_event` are civil-hour bins 0–23. `month` is civil calendar month.
`count`, `n_posts` and related columns are group counts. The annual primary
cohort totals 2,933,116 posts, excluding the union of the three fixed comparison
sets and the incomplete January 1/December 31 local dates. Each country has
364 eligible annual dates. Counts in the original diagnostic and internal DST
windows have different inclusion rules and should not be substituted for that
annual cohort.

Local entropy is the saved log-squared tenth-neighbor distance score relative
to a fixed annual country comparison set. Global entropy is a ridge-regularized
Gaussian covariance-volume score, in nats, calculated at a fixed sample size.
The within-pool KL diagnostic is a separate estimator. Scores from these
different constructions are not on an interchangeable scale.

Phase quantities ending in `_h` are in hours; phase differences are wrapped
to [-12,+12). Event day 0 is March 10, 2024 for US/Canada or March 31 for UK;
India is aligned separately to both dates. Empty CSV fields indicate missing
or withheld values, not zero. Retain weak-fit/reliability flags. Bootstrap and
HC3 phase ranges are conditional on the score construction; shuffle and
subsample bands describe their respective spreads, not population confidence
intervals. The saved five-day ranges include zero and do not establish a
biological adjustment time.

## What can be reproduced

Run `python code/reproduce_aggregate.py` from `revision_2026_12` after installing
`requirements.txt`. It reproduces Figure 1B as a standalone panel, and Figures
3, 5 and 7 from these public tables, writing to `aggregate_reproduction/`.
It also recalculates the all-country solar correlations used in Figure 2E–H.
The original rendering functions are reused. The remaining published entropy
heatmap summaries are available in the same tables.

This supports reproduction from the saved aggregates and estimates; it does
not permit recalculating text embeddings, post-level scores, the original
randomizations, block-bootstrap distributions or daily HC3 fits from raw posts.
The original full `code/reproduce.py` additionally requires separately supplied
inputs: the unchanged map assets for Figures 1A/S2, the date-hour DST heatmap
table for Figure 2I–L, the per-post cluster
projection for Figure 6, external emotion-profile digitizations for Figure 4,
and conceptual-example inputs for S1. Those inputs are outside this aggregate
data release and its license. The completed figures remain in `Figures/`.

The fine-grained DST heatmap table is withheld from this public release because
eight date-hour cells contain fewer than five posts, including one single-post
cell. No cells were removed from the manuscript's analysis: the saved daily
and five-day phase estimates retain the original analysis and are shared here.
The public package therefore does not reproduce the daily DST heatmaps from
numerical inputs. This is a release choice for this dataset, not a claim that
five posts is a universal privacy threshold.

Raw Reddit data must be obtained through an authorized access route under the
applicable terms. This repository does not grant access to or a license for
the original submissions.
