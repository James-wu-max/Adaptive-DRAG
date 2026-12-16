from pathlib import Path
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
d=Path(__file__).resolve().parent
s=json.loads((d/'statistics.json').read_bytes())['groups']
plt.rcParams.update({'font.family':'Microsoft YaHei','axes.unicode_minus':False,'font.size':10,'pdf.fonttype':42})
blue='#126b78';black='#142f48';grey='#556b7e';red='#ba582e'
fig,(a,b)=plt.subplots(1,2,figsize=(12.3,5.8),gridspec_kw={'width_ratios':[1.35,1]})
fig.subplots_adjust(left=.19,right=.966,top=.76,bottom=.19,wspace=.20)
fig.text(.048,.91,'四个新题集和三个旧档案的配对结果',color=black,weight='bold',fontsize=17)
fig.text(.048,.834,'比较新方案 Hcal 与原版 DRAG。每库 500 题，横线表示未校正的 95% 配对区间。',color=grey,fontsize=11)
data=['HotpotQA','2wiki','TriviaQA','PopQA','NQ','StrategyQA','MuSiQue']
labels=['HotpotQA','2Wiki','TriviaQA','PopQA','NQ（旧）','StrategyQA（旧）','MuSiQue（旧）']
for ax,title in [(a,'EM 变化（百分点）'),(b,'全流程 token 节省比例')]:
 ax.set_title(title,pad=12,color=black,fontsize=12)
 ax.set_ylim(6.5,-.65)
 for z in range(0,7,2):ax.axhspan(z-.48,z+.48,color='#eff4f8',zorder=-2)
 ax.axhline(3.5,lw=.85,color='#b6c4cf')
 ax.grid(axis='x',lw=.6,ls=':',color='#c9d6dc')
 ax.spines[['top','left','right']].set_visible(False);ax.spines['bottom'].set_color('#9badb6')
 ax.tick_params(colors=grey,left=False)
a.set_yticks(range(7),labels);b.set_yticks([]);a.set_xlim(-2,13);b.set_xlim(0,35)
a.axvline(0,lw=1,color=grey)
for i,k in enumerate(data):
 t=s[k]['tests']['R3'];lo,hi=[v*100 for v in t['ci'][0]];delta=t['delta'][0]*100
 c=blue if lo>0 else grey
 a.plot([lo,hi],[i,i],lw=2.2,color=c);a.scatter([delta],[i],color=c,edgecolor='white',s=53,zorder=3)
 a.text(hi+.35,i,f'{delta:+.2f}',va='center',color=c)
 if t['saving'] is None:b.text(1,i,'缺逐调用用量',va='center',color=grey)
 else:
  v=100*t['saving'];b.barh(i,v,color=blue,height=.45)
  b.text(v+.7,i,f'{v:.1f}%',va='center',color=blue)
fig.text(.048,.07,'多跳主分析只包含 HotpotQA 和 2Wiki。TriviaQA、PopQA 用于迁移检验，旧档案不纳入新题统计。',color=grey,fontsize=9.5)
fig.savefig(d/'transfer.png',dpi=165);fig.savefig(d/'transfer.pdf')
plt.close(fig)
fig,(a,b)=plt.subplots(1,2,figsize=(12.4,5.5),gridspec_kw={'width_ratios':[1.15,1]})
fig.subplots_adjust(left=.08,right=.96,top=.75,bottom=.24,wspace=.35)
fig.text(.042,.91,'多跳新题的质量与成本，以及 96 道比较题的消融',fontsize=16,weight='bold',color=black)
fig.text(.042,.828,'左图越靠左上越好。右图只比较真正需要在第二轮复核的样本。',color=grey,fontsize=10.5)
t=s['macro'];m=t['means']
for ax in (a,b):
 ax.spines[['top','right','left']].set_visible(False);ax.spines['bottom'].set_color('#a5b4bf');ax.tick_params(left=False,colors=grey)
a.set_xlim(8850,12600);a.set_ylim(38.75,45.0)
a.set_ylabel('宏 F1（%）',color=black);a.set_xlabel('每题全流程 token',color=black)
a.grid(ls=':',lw=.65,color='#c8d5dc')
for k,label,dx,dy,c in [('R3','原版 DRAG',-70,-15,red),('TG','旧 TG',-9,19,grey),('AgreeT','简单早停＋约束',0,-20,grey),('T','固定三轮＋约束',-62,9,grey),('G','仅原早停',-12,-14,grey),('Hcal','新方案',-25,15,blue),('Budget','同预算混合',-25,9,grey)]:
 x,y=m[k][2],m[k][1]*100
 a.scatter([x],[y],s=62,c=c,edgecolor='white',zorder=4)
 a.annotate(label,(x,y),xytext=(dx,dy),textcoords='offset points',color=c,fontsize=9.5,arrowprops={'arrowstyle':'-','color':c,'lw':.75})
b.set_xlim(0,57);b.set_xlabel('答对题数（共 96 题）',color=black)
names=['第三轮原判','单序','双序平均','双序＋文档校准','均匀随机期望']
for i,(k,c) in enumerate(zip(['R3','H','Hsym','Hcal','Hrand'],[red,grey,blue,blue,'#9caeb7'])):
 val=t['tail'][k][0];b.barh(i,val,height=.58,color=c);b.text(val+.8,i,f'{val:g}',va='center',color=c)
b.set_yticks(range(5),names);b.invert_yaxis()
fig.text(.042,.063,'同预算混合按库匹配平均 token。两序平均与文档校准均使用对称合并。随机组数字为数学期望。',color=grey,fontsize=9)
fig.savefig(d/'ablation.png',dpi=165);fig.savefig(d/'ablation.pdf')
