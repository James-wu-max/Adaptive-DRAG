from pathlib import Path
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
d=Path(__file__).resolve().parent
s=json.loads((d/'statistics.json').read_bytes())
plt.rcParams.update({'font.family':'Microsoft YaHei','axes.unicode_minus':False,'font.size':10,'pdf.fonttype':42})
navy='#172e48';grey='#506980';teal='#007969';copper='#b75725'
fig,(a,b)=plt.subplots(1,2,figsize=(12.4,5.6),gridspec_kw={'width_ratios':[1.16,1]})
fig.subplots_adjust(left=.075,right=.965,top=.76,bottom=.20,wspace=.40)
fig.text(.04,.91,'共享 DRAG 检索结果，比较回答策略',fontsize=17,weight='bold',color=navy)
fig.text(.04,.836,'HotpotQA 与 2Wiki 各 500 题。左图越靠左上越好，右图为 Hcal 减各对照的宏 F1 差及 95% 配对区间。',fontsize=10.5,color=grey)
for ax in (a,b):
    ax.spines[['top','right']].set_visible(False)
    for k in ['left','bottom']:ax.spines[k].set_color('#b2bec9')
    ax.tick_params(colors=grey,left=False);ax.grid(axis='x',color='#c6d3de',ls=':',lw=.8)
a.set_ylabel('宏 F1（%）',color=navy);a.set_xlabel('每题全流程平均 token',color=navy)
a.set_ylim(27.5,46.5);a.set_xlim(7800,14000)
items=[('Hcal','Hcal',teal,-32,16),('AgreeT','简单早停＋约束',grey,9,-12),('R3','DRAG',copper,-55,-13),('DRIFT','DRIFTPolicy',grey,-45,13),('FreeMAD','Free-MAD-N',grey,-46,12),('LASE','LASE',grey,9,4)]
for k,name,c,dx,dy in items:
    v=s['macro']['means'][k];x=v[2];y=v[1]*100
    a.scatter([x],[y],c=c,s=72,zorder=5,lw=1,edgecolors='white')
    a.annotate(name,(x,y),xytext=(dx,dy),textcoords='offset points',color=c,fontsize=9.5,arrowprops={'arrowstyle':'-','color':c,'lw':.7})
b.axvline(0,color='#6c8398',lw=1);b.set_xlim(-2.7,18.9);b.set_ylim(4.6,-.6)
b.set_yticks(range(5),[t[1] for t in items[1:]])
b.set_xlabel('F1 差（百分点）',color=navy);b.spines['left'].set_visible(False)
for i,(k,name,c,dx,dy) in enumerate(items[1:]):
    u=s['macro']['tests'][k];lo,hi=[v*100 for v in u['ci'][1]];y=u['delta'][1]*100
    if not i%2:b.axhspan(i-.42,i+.42,color='#eff4f8',zorder=-3)
    b.plot([lo,hi],[i,i],lw=2.1,color=c)
    b.scatter([y],[i],s=49,zorder=4,color=c,edgecolors='white')
    b.text(hi+.35,i,f'{y:+.2f}',va='center',color=c,fontsize=9)
fig.text(.045,.075,'三项近期方法均为同一模型和检索材料下的适配。区间未校正；方法间的证据访问方式、发言结构和回答长度分布不同。',fontsize=9,color=grey)
fig.savefig(d/'comparison.png',dpi=145)
fig.savefig(d/'comparison.pdf')
