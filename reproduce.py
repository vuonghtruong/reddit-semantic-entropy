"""Regenerate all manuscript figures and summary results from processed data."""
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'code'))

import numpy as np
import pandas as pd
from figure_style import apply
from render_profiles_and_checks import figure1,figure2,figure7,supplementary,read
from render_figures_3_to_6 import figure3,figure4,figure5,figure6
from render_s1 import render as figure_s1


def annual_results(data, results):
    """Refit the annual curves; retain uncertainty and permutation estimates."""
    W=2*np.pi/24
    X=np.c_[np.ones(24),np.cos(W*np.arange(24)),np.sin(W*np.arange(24))]
    profiles=[('local',read(data/'core/local_hour.csv'),'local_mean'),
              ('global',read(data/'estimator_checks/annual_global_hourly.csv'),'global_mean')]
    for kind,table,score in profiles:
        name='Table_1_corrected_local.csv' if kind=='local' else 'Table_2_corrected_global.csv'
        saved=read(data/'estimator_checks'/name).set_index('country')
        records=[]
        for country,q in table.groupby('country',sort=False):
            y=q.sort_values('hour')[score].to_numpy()
            beta=np.linalg.lstsq(X,y,rcond=None)[0]
            fit=X@beta
            p=saved.loc[country]
            row=dict(country=country,mesor=beta[0],amplitude=np.hypot(beta[1],beta[2]),
                     phase_h=np.arctan2(beta[2],beta[1])% (2*np.pi)/W,
                     r_squared=1-np.sum((y-fit)**2)/np.sum((y-y.mean())**2),
                     p_fdr=p['p_within_date_fdr'] if kind=='local' else p['p_fdr'])
            for column in ['n_posts','n_query_posts','amplitude_ci_low','amplitude_ci_high','phase_ci_low','phase_ci_high']:
                if column in p.index:row[column]=p[column]
            records.append(row)
        pd.DataFrame(records).to_csv(results/f'Table_{1 if kind=="local" else 2}.csv',index=False)
    read(data/'estimator_checks/Table_exploratory_legacy_KL.csv').to_csv(results/'Within_pool_entropy.csv',index=False)
    read(data/'estimator_checks/five_day_phase.csv').query('scheme == "nonoverlap"').to_csv(results/'DST_five_day.csv',index=False)


def main():
    data=ROOT/'data';out=ROOT/'Figures';results=ROOT/'Results'
    out.mkdir(exist_ok=True);results.mkdir(exist_ok=True)
    apply()
    figure1(data,data/'assets',out)
    figure2(data,out,results)
    figure3(data,out).to_csv(results/'Entropy_sentiment_correlations.csv',index=False)
    figure4(data,out).to_csv(results/'Emotion_profile_correlations.csv',index=False)
    figure5(data,out).to_csv(results/'Count_ordered_slopes.csv',index=False)
    figure6(data,out).to_csv(results/'Cluster_summary.csv',index=False)
    figure7(data,out)
    figure_s1(data,out)
    supplementary(data,data/'assets',out)
    annual_results(data,results)
    print('Saved Figures 1–7 and S1–S3 to Figures/ and summary tables to Results/.')


if __name__=='__main__':main()
