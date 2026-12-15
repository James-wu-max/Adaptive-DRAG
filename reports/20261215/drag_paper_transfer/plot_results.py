from pathlib import Path
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
d=Path(__file__).resolve().parent
s=json.loads((d/'transfer_statistics.json').read_bytes())
s['PopQA']=json.loads((d/'panel_statistics.json').read_bytes())['PopQA']
labels=['HotpotQA','2wiki','MuSiQue','NQ','TriviaQA','PopQA','StrategyQA']
fig,(a,b)=plt.subplots(1,2,figsize=(12.8,6.5),gridspec_kw={'width_ratios':[1.45,1]})
plt.rcParams.update({'axes.unicode_minus':False})
font='Microsoft YaHei';ink='#142f43';green='#007963';grey='#597081'
fig.subplots_adjust(left=.16,bottom=.22,top=.76,right=.96,wspace=.19)
fig.text(.045,.918,'目标约束与早停能否迁移到其他数据集？',fontfamily=font,fontsize=18,fontweight='bold',color=ink)
fig.text(.045,.85,'与本地同题原版 DRAG 配对比较，圆点为 EM 变化，横线为未校正的 95% 置信区间。',fontfamily=font,fontsize=11,color=grey)
a.set_title('准确率变化（百分点）',fontfamily=font,color=ink,fontsize=12,pad=12)
b.set_title('全流程模型 token 节省比例',fontfamily=font,color=ink,fontsize=12,pad=12)
for ax in (a,b):
    ax.set_ylim(6.65,-.65)
    for y in range(7):
        if y%2==0:ax.axhspan(y-.48,y+.48,color='#f2f6f8',zorder=-2)
    ax.spines[['left','right','top']].set_visible(False)
    ax.spines['bottom'].set_color('#9baeb9');ax.tick_params(colors=grey,left=False)
    ax.grid(axis='x',linestyle=':',color='#cad6de',zorder=-1)
a.axvline(0,color=grey,linewidth=1)
low=min(100*s[k]['paired']['TG-R3']['ci'][0][0] for k in labels)
high=max(100*s[k]['paired']['TG-R3']['ci'][0][1] for k in labels)
a.set_xlim(min(-6,low-1),max(10,high+3.6))
b.set_xlim(0,max(38,100*max((s[k]['paired']['TG-R3']['saving'] or 0) for k in labels)+6))
b.set_yticks([])
a.set_yticks(range(7),[('2Wiki' if k=='2wiki' else k)+'    '+str(s[k]['n']) for k in labels],fontfamily=font,fontsize=10,color=ink)
for i,k in enumerate(labels):
    r=s[k]['paired']['TG-R3'];l,h=np.array(r['ci'][0])*100;y=r['delta'][0]*100
    color=green if l>0 else '#af542f' if y<0 else grey
    a.plot([l,h],[i,i],lw=2.1,color=color,solid_capstyle='round')
    a.scatter([y],[i],s=55,color=color,zorder=3,edgecolor='white',lw=1)
    a.text(h+.32,i,f'{y:+.2f}',va='center',color=color,fontsize=9.5)
    if r['saving'] is None:
        b.text(.6,i,'旧档案未记录 token',fontfamily=font,color=grey,va='center',fontsize=10)
    else:
        v=r['saving']*100
        b.barh(i,v,height=.44,color='#267c9b')
        b.text(v+.55,i,f'{v:.1f}%',va='center',color=ink)
fig.text(.045,.105,'HotpotQA、2Wiki 已参与开发。TriviaQA 为 100 题，PopQA 为 32 题。StrategyQA 按已保存文本估计发言是否截断。',fontfamily=font,color=grey,fontsize=9.5)
fig.text(.045,.056,'新增样本里只有 NQ 的 1 道题实际进入受限末轮，因此迁移结果主要反映早停。',fontfamily=font,color=grey,fontsize=9.5)
fig.savefig(d/'transfer.png',dpi=150,facecolor='white')
