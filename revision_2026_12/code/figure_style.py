"""Display settings matching the user's SCN infradian figure set."""
from pathlib import Path
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.text import Text

WIDTH_MM = 175
BLUE, RED, ORANGE, GRAY = '#255FAD', '#C94D40', '#D77F32', '#7C828B'

def apply():
    plt.rcParams.update({
        'font.family': 'sans-serif', 'font.sans-serif': ['Arial', 'DejaVu Sans'],
        'font.size': 8, 'axes.titlesize': 9, 'axes.labelsize': 8,
        'xtick.labelsize': 8, 'ytick.labelsize': 8, 'legend.fontsize': 8,
        'axes.linewidth': 1.6, 'lines.linewidth': 1.75,
        'xtick.major.width': 1.35, 'ytick.major.width': 1.35,
        'xtick.major.size': 3.8, 'ytick.major.size': 3.8,
        'xtick.direction': 'out', 'ytick.direction': 'out',
        'xtick.major.pad': 3, 'ytick.major.pad': 3,
        'pdf.fonttype': 42, 'ps.fonttype': 42, 'svg.fonttype': 'none',
        'figure.facecolor': 'white', 'savefig.facecolor': 'white',
        'savefig.bbox': None, 'axes.grid': False,
    })

def clean(ax):
    ax.spines[['top', 'right']].set_visible(False)
    for spine in ax.spines.values():
        spine.set_linewidth(1.6)
    ax.grid(False, which='both')

def panel_label(ax, label, x=-.18, y=1.12):
    return ax.text(x, y, label, transform=ax.transAxes, fontsize=12,
                   fontweight='bold', ha='left', va='top', clip_on=False)

def save(fig, output, name):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    for ax in fig.axes:
        ax.grid(False, which='both')
    fig.canvas.draw()
    fig.savefig(output/(name+'.png'), dpi=600, bbox_inches=None)
    fig.savefig(output/(name+'.pdf'), dpi=600, bbox_inches=None)
    text_audit=[]
    for text in fig.findobj(Text):
        if text.get_visible() and text.get_text():
            text_audit.append({'text': text.get_text(), 'font_pt': text.get_fontsize()})
    (output/(name+'_style.json')).write_text(json.dumps({
        'width_mm': float(fig.get_figwidth()*25.4),
        'height_mm': float(fig.get_figheight()*25.4),
        'font': 'Arial', 'axis_width_pt': 1.6, 'texts': text_audit,
    }, indent=2), encoding='utf-8')
    plt.close(fig)
