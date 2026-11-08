from save_audit_batch import save
rows=[]
rows.append(('pkg_817902fe47a2b1','partial','partial',['Wilbury member George Harrison','Other members of the Traveling Wilburys on this track were Bob Dylan'],'GeorgeHarrison与BobDylan均为曲目成员，但本包未给1990时间，只有1961旧版及无年份捐曲名单，时间限定缺口仍在；问题要求任一成员，不能把只收BobDylan的gold当唯一可能事实答案。',False))
for pkg in ['pkg_9882cd8a7601af','pkg_aba0d976c1f9ae','pkg_e5c4d2cc4947fa']:
 rows.append((pkg,'full','full',['Wilbury member George Harrison','Other members of the Traveling Wilburys on this track were Bob Dylan','1990'],'歌曲片段给George成员及同曲BobDylan等成员，另给1990发行或同名慈善专辑日期。题目要求一名成员，George与gold Bob均有据，不因标签只列一名就否认有据替代答案。',False))
for pkg in ['pkg_5708a5369ec8d0','pkg_5e491dd1af17aa','pkg_6bd706f44da50e','pkg_eae9de6f58f5e1']:
 rows.append((pkg,'full','full',['from the ABC television series ""Desperate Housewives""','narrator of the series from beyond the grave'],'MaryAlice所属电视剧及死后旁白身份在同一连续原句中，直接支持目标剧名。参考集合虽含噪声别名，至少DesperateHousewives与原句吻合。',False))
for pkg in ['pkg_843c7de340ca3c','pkg_99d4e5a7800194','pkg_b8cd39b1423e75','pkg_cbf2a7e57953ed']:
 rows.append((pkg,'full','full','Burley tobacco is a light air-cured tobacco','原句直接将Burley定义为烟草品种，充分支持预测tobacco及参考集合中的Tobacco，无需外部推断。',False))
save(rows)
