from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import json,numpy as np
d=Path(__file__).resolve().parent
s=json.loads((d/'stats.json').read_bytes())['batches']
plt.rcParams.update({'font.family':'Microsoft YaHei','axes.unicode_minus':False,'font.size':10,'axes.titleweight':'bold'})
fig,axes=plt.subplots(1,2,figsize=(12.5,5.5))
fig.subplots_adjust(left=.065,right=.98,bottom=.19,top=.78,wspace=.22)
ink='#13283d'
fig.text(.055,.91,'DRAG 回答阶段   |   质量与生成成本',fontsize=19,color=ink,weight='bold')
fig.text(.055,.835,'横轴为每题全流程平均 token，纵轴为两数据集等权 F1。越靠左上，成本越低、质量越高。',color='#52667b',fontsize=11)
for i,(b,title) in enumerate([('full1000','主档案  ·  1,000 题'),('ecad936','复核档案  ·  936 题')]):
    ax=axes[i];t=s[b]['summaries']['macro']
    ax.set_title(title,loc='left',fontsize=12,pad=10,color=ink)
    ax.set_xlim(5300,12900);ax.set_ylim([42.65,47.6] if not i else [39.15,45.5])
    ax.set_xlabel('平均 token',color=ink);ax.set_ylabel('F1（%）',color=ink)
    ax.grid(True,color='#e1e8ee',linewidth=.8);ax.set_axisbelow(True)
    ax.spines[['right','top']].set_visible(False)
    for k in ['left','bottom']:ax.spines[k].set_color('#b2bfca')
    ax.tick_params(colors='#445a70',labelsize=9)
    tags={'R1':('一轮',(5,-12)),'R2':('两轮',(-18,-14)),'R3':('原版 DRAG',(-47,-14)),'Vote':('三轮投票',(-3,-17) if not i else (-10,-14)),
          'G':('只早停',(5,-10) if not i else (-43,-10)),'TL':('约束＋追踪',(-50,9)),
          'TLG':('完整方法',(-5,11) if not i else (-28,10)),'BudgetTL':('同预算混合',(-60,6) if not i else (5,-14))}
    for k,(label,offset) in tags.items():
        _,f,x=t[k]['mean'][:3]
        c={'R3':'#bc582c','TLG':'#00796b','BudgetTL':'#6e51a0'}.get(k,'#607a92')
        ax.scatter(x,100*f,s=90 if k in ['R3','TLG'] else 45,c=c,marker='D' if k=='BudgetTL' else 'o',edgecolors='white',linewidth=.75,zorder=3)
        ax.annotate(label,(x,100*f),xytext=offset,textcoords='offset points',color=c,fontsize=9,weight='bold' if k in ['R3','TLG'] else 'normal')
    x=t['TLG']['mean'][2]
    ax.plot([x,x],[t[k]['mean'][1]*100 for k in ['BudgetTL','TLG']],ls=':',lw=1.3,c='#6e51a0',zorder=1)
fig.text(.055,.035,'同预算混合按数据集匹配总成本，保留约束和追踪。各点为开发轨迹回放均值，区间见结果表。',color='#52667b',fontsize=9)
fig.savefig(d/'quality_cost.png',dpi=155,facecolor='white')
