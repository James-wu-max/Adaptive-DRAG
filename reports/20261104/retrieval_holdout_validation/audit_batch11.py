from save_audit_batch import save
rows=[]
for pkg in ['pkg_02134985b5efa3','pkg_683a0b3294365d','pkg_f82c04fa34644d','pkg_ff0007d1016627']:
 rows.append((pkg,'partial','partial',['directed by Mariano Laurenti','film by Ventura Pons'],'两部片导演身份有据，最多补到Pons1945出生，始终未给MarianoLaurenti的出生年。RenéLaurentin、CamilloLaurenti、DeLaurentiis等近名人物不是他；不拿片子上映年或近名人物生年替换目标生日。',False))
for pkg in ['pkg_0933951d4d795b','pkg_2efb3ffd8f5742','pkg_66d4856f65b4d4','pkg_6ecc93e497d4a2']:
 rows.append((pkg,'partial','partial','Forest Hill is a village in Rapides Parish, Louisiana, United States.','美国一侧明确，另一侧只有Sine/EinSiniya/Sinan/Sinadil等近名地点或根本无DoSineh；未建立DoSineh国别。No命中标签不等于两地国家比较已完成，也不将仅错近名召回自动记为已证实答案错连。',False))
rows.append(('pkg_57659bb7c94ca7','full','full',['wife and partner of explorer, adventurer, and writer Sir Richard Francis Burton','died on October 20, 1890, in Trieste, Austria-Hungary [now in Italy]'],'正确丈夫身份和其死亡城市/当时国家/现代国家都在包内；虽混有演员RichardBurton的1984瑞士死亡，最终使用的是明确1821–1890探险家的句子。',False))
for pkg,quote in [('pkg_6b320dfce0858c','20 October 1890 of a heart attack.'),('pkg_7b941755816050','She was the wife and partner of explorer, adventurer, and writer Sir Richard Francis Burton'),('pkg_9f53bdd8438877','20 October 1890 of a heart attack.')]:
 rows.append((pkg,'partial','partial',quote,'丈夫身份或死亡日期有据，但Trieste未出现在这个实际发送包；Mortlake/London是合葬地点，不是死亡地，不能代替该关系。',False))
save(rows)
