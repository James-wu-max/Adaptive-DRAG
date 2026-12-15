"""Create one paired-effect figure, using the pre-specified methods only."""
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
D=Path(__file__).resolve().parent
s=json.loads((D/'statistics.json').read_bytes())['results']['macro']['tests']
plt.rcParams.update({'font.family':'Microsoft YaHei','axes.unicode_minus':False,'font.size':10})
fig,axs=plt.subplots(1,2,figsize=(12,5.4))
fig.subplots_adjust(left=.205,right=.975,bottom=.195,top=.755,wspace=.12)
fig.text(.04,.90,'1,000 道新题  |  TG 相对各对照的差值',fontsize=17,weight='bold',color='#1b3149')
fig.text(.04,.82,'右侧代表 TG 的分数更高或 token 更少。横线为按数据集分层的配对 95% 区间。',color='#445b71')
items=['R3','AgreeT','G','T','Budget']
names=['原版 DRAG','简单同答早停＋约束','仅早停','仅末轮约束','同预算随机分配']
for ax,title,i in zip(axs,['F1 差值（百分点）','全流程 token 节省（%）'],[1,2]):
    ax.set_title(title,fontsize=12,weight='bold',color='#1b3149',pad=10)
    ax.set_ylim(4.55,-.55)
    ax.set_xlim((-1.8,4.65) if i==1 else (-3.2,24.8))
    ax.set_yticks(range(5),names if i==1 else ['']*5)
    ax.spines[['right','top','left']].set_visible(False)
    ax.spines['bottom'].set_color('#9aafbf')
    ax.tick_params(left=False,colors='#42566b')
    ax.axvline(0,lw=1,color='#7691a5');ax.grid(axis='x',lw=.5,alpha=.4)
    for j,k in enumerate(items):
        v=s[k];lo,hi=[x*100 for x in v['ci'][i]]
        value=100*(v['delta'][1] if i==1 else v['saving'])
        if j%2==0:ax.axhspan(j-.45,j+.45,color='#f0f5f8',zorder=-2)
        c='#08785e' if lo>0 else '#9a502f' if value<0 else '#496e8b'
        ax.plot([lo,hi],[j,j],color=c,lw=2.3)
        ax.scatter([value],[j],s=53,c=c,edgecolors='white',linewidths=1,zorder=3)
        ax.annotate(f'{value:+.2f}' if abs(value)>=.005 else '≈ 0',(hi,j),xytext=(7,0),textcoords='offset points',va='center',color=c)
fig.text(.04,.055,'HotpotQA、2Wiki 各 500 题。区间未校正。显著性以预设的 Holm 10 检验为准。同预算对照按各库实测总量配平。',fontsize=9,color='#42566b')
fig.savefig(D/'effects.png',dpi=145)
