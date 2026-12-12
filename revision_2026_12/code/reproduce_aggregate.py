"""Replot entropy/volume results using only the public aggregate tables."""
from pathlib import Path
import argparse
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

from figure_style import apply, clean, save, panel_label, BLUE, RED
from render_profiles_and_checks import read, cosinor, figure7, COUNTRIES, SHORT
from render_figures_3_to_6 import figure3, figure5
from solar_correlations import calculate as calculate_solar


def figure1b(data, out):
    table = read(data / 'core/local_hour.csv')
    fig, axes = plt.subplots(1, 4, figsize=(175/25.4, 48/25.4))
    fig.subplots_adjust(left=.1, right=.98, bottom=.28, top=.82, wspace=.48)
    for i, (ax, country, short) in enumerate(zip(axes, COUNTRIES, SHORT)):
        q = table.loc[table.country.eq(country)].sort_values('hour')
        x, y = cosinor(q.hour, q.local_mean)
        ax.plot(x, y, color=RED, lw=1.75)
        ax.errorbar(q.hour, q.local_mean,
                    yerr=np.array([q.local_mean-q.ci_low, q.ci_high-q.local_mean]),
                    fmt='o', ms=2.8, color=BLUE, elinewidth=1.1, capsize=1.3)
        ax.set(xlim=(-.5,24), xticks=[0,6,12,18,24], xlabel='Local time (h)')
        ax.set_title(short, fontsize=9, pad=7)
        clean(ax)
        if i == 0:
            ax.set_ylabel('Local semantic entropy')
            panel_label(ax, 'B', x=-.45, y=1.23)
    save(fig, out, 'Figure_1B')
    table.to_csv(out / 'Figure_1B_plot_data.csv', index=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    root = args.root.resolve()
    out = (args.output or root / 'aggregate_reproduction').resolve()
    out.mkdir(parents=True, exist_ok=True)
    apply()
    data = root / 'source_data'
    figure1b(data, out)
    calculate_solar(data, out / 'solar_analysis')
    result = {'Figure_3': figure3(data, out), 'Figure_5': figure5(data, out)}
    figure7(data, out)
    (out / 'aggregate_render_audit.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
    print('Reproduced Figure 1B, Figures 3, 5 and 7, and solar correlations from public aggregates.')


if __name__ == '__main__':
    main()
