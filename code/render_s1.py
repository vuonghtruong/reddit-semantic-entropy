"""Restyle the manuscript's saved conceptual example without rerunning its test."""
from pathlib import Path
import textwrap
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from figure_style import apply,clean,save,panel_label,BLUE,RED,GRAY


def render(inputs,output):
    apply()
    values=pd.read_csv(inputs/'core/conceptual_example.csv',float_precision='round_trip')
    fig=plt.figure(figsize=(175/25.4,115/25.4))
    grid=fig.add_gridspec(2,2,left=.115,right=.97,bottom=.14,top=.91,hspace=.55,wspace=.43,height_ratios=[.95,1])
    ax=fig.add_subplot(grid[0,:]);ax.axis('off');panel_label(ax,'A',x=-.095,y=1.12)
    for x,key,label,color in [(0,'same_topic_sentence','Same topic',BLUE),(.54,'different_topics_sentence','Different topics',RED)]:
        ax.text(x,1.04,label,transform=ax.transAxes,color=color,fontweight='bold',fontsize=9,va='top')
        for i,sentence in enumerate(values[key]):
            ax.text(x,.85-i*.235,textwrap.fill(sentence,width=37),transform=ax.transAxes,fontsize=8,va='top',linespacing=1.1)
    ax=fig.add_subplot(grid[1,0])
    same=np.array(values['same_topic_local']);different=np.array(values['different_topics_local'])
    for i,y,color in [(0,same,BLUE),(1,different,RED)]:
        ax.scatter(i+np.array([-.07,-.025,.025,.07]),y,color=color,s=17,alpha=.65,edgecolors='none')
        ax.scatter(i,y.mean(),color=color,s=28,marker='D',zorder=4)
    ax.plot([0,0,1,1],[.72,.75,.75,.72],color=GRAY,lw=1.1)
    ax.text(.5,.77,'**',ha='center',fontsize=9)
    ax.set(xlim=(-.42,1.42),ylim=(-.08,.85),xticks=[0,1],xticklabels=['Same\ntopic','Different\ntopics'],yticks=[0,.2,.4,.6,.8],ylabel='Local semantic entropy')
    clean(ax);panel_label(ax,'B',x=-.24,y=1.12)
    ax=fig.add_subplot(grid[1,1]);g=values['global_entropy'].dropna().to_numpy();gz=(g-g.mean())/g.std()
    ax.bar([0,1,2],gz,color=[BLUE,RED,'#3D8E62'],width=.62,alpha=.78)
    ax.axhline(0,color=GRAY,lw=1.1)
    ax.set(xticks=[0,1,2],xticklabels=['Same\ntopic','Different\ntopics','Combined'],ylabel='Global semantic entropy (z)',ylim=(-.92,1.72),yticks=[-1,0,1])
    clean(ax);panel_label(ax,'C',x=-.27,y=1.12)
    save(fig,output,'Figure_S1')
