# Circadian semantic exploration

Processed data and Python scripts for *Circadian Modulation of Semantic Exploration in Social Media Language* (Python 3.10–3.13).

```bash
python -m pip install -r requirements.txt
python reproduce.py
```

The script regenerates Figures 1–7 and S1–S3 in `Figures/` and summary results in `Results/`.

Only processed data and plotting assets are included. Raw Reddit text, post/author identifiers and individual embeddings are not shared. The DST heatmaps and cluster scatterplots use saved raster plotting assets; the other panels are calculated from the supplied summary tables. Saved uncertainty estimates and permutation results are retained.

The authors' processed data are shared under [CC BY 4.0](LICENSE). The digitized emotion profiles are adapted from [Dzogang et al. (2017)](https://doi.org/10.1177/2398212817744501), [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). Map assets retain their original rights.
