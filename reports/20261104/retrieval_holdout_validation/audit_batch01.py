from save_audit_batch import save
rows=[]
for pkg,quote in [
 ('pkg_175f5cc372b477','The Oregon Trail is a historic 2,000-mile (3,200-km) trail'),
 ('pkg_2e62021c9c709e','Crew and passengers alike were noted to join in at heaving the capstan around.'),
 ('pkg_385ffebe54bd7c','Crew and passengers alike were noted to join in at heaving the capstan around.'),
 ('pkg_bcf11aeebf8a34','These songs do not appear to correspond to any shanty known from later eras.')]:
 rows.append((pkg,'partial','partial',quote,'资料介绍陆路Oregon Trail和船上/港口歌曲，没有旅行者在该路线是否实际唱海员歌的原句。体裁惯例不能证明历史上从未唱过，No只是部分背景推断；查询文字不作事实。',False))
for pkg in ['pkg_866c10b5ffa70f','pkg_9f103beb5b57e7','pkg_a8b5660fa09473','pkg_e079cddd0f85b9']:
 rows.append((pkg,'partial','partial','Its diet is omnivorous, composed of grasses, roots, berries and other fruits, bark, fungi, insects, eggs and carrion.','食性明确，但包内没有温室可供食物及数量的前提；极端温度和其他物种材料不能填补环境缺口，No未被整个条件链充分支持。',False))
for pkg,quote in [('pkg_20f8d2cb9d1309','over 90% of the deeper Black Sea volume is anoxic water.'),('pkg_5f9c668f44f8f9','Sunlight does not reach this zone'),('pkg_a5f774e9bba209','of the Black Sea reaches a maximum depth of just south of Yalta')]:
 rows.append((pkg,'partial','partial',quote,'有深层/光照带背景，但黑海最大深度数值缺失，或未把最深处与无光带对应；缺氧不直接等于没有阳光，不能补包外深度知识。',False))
rows.append(('pkg_78888c4d13a346','full','full',['maximum depth of 2,212 m south of Yalta','Extending from the bottom of the photic zone down to the seabed is the aphotic zone, a region of perpetual darkness.'],'同包给黑海深度2000–2212m、弱光带约1000m及其下永久黑暗无光带，比较充分支持No。',False))
rows.append(('pkg_090c0242907320','unsupported','partial','Membership included Alexander Graham Bell','Bell参与优生学且美国绝育法被纳粹借鉴，没有会反对的个人态度依据，也无法验证对整个纳粹政策的反事实立场。No不受直接支持，gold Yes亦仅部分投射。',False))
for pkg in ['pkg_8fbae4988e6514','pkg_e65d6e2cb50a67','pkg_edeaa4effdce5c']:
 rows.append((pkg,'partial','partial',["California's compulsory sterilization law was used as a model for that of Nazi Germany",'Alexander Graham Bell'],'有Bell优生学参与与政策传播线索，但参加美国优生学不等于支持所有纳粹政策；反事实个人立场未记录。Yes仅部分推断，保留问题范围歧义。',False))
for pkg in ['pkg_3b19989db6d702','pkg_e0c1543411d479','pkg_e8a8c46e6bda4c']:
 rows.append((pkg,'partial','partial','Design work on the AK-47 began in 1945.','只给AK设计/服役的1945–1949年，未给Seven Years War年代；No依赖包外历史知识完成比较，非全链支持。',False))
rows.append(('pkg_fed1d276ca21b2','full','full',['Design work on the AK-47 began in 1945.','global conflict fought between 1756 and 1763.'],'两组年代均在实际发送文档中，战争结束早于AK设计约两个世纪，时间比较充分支持No。',False))
save(rows)
