from save_audit_batch import save
rows=[]
for pkg in ['pkg_019806ca4e4081','pkg_30262976f72255','pkg_c159b4cad42bcb','pkg_f3b82b231b1294']:
 rows.append((pkg,'partial','partial','the team was led by Alastair Cook.','2009–10或2016巡回中Cook队长身份有据，但题目earlierthisyear没有文档/问题采集年份锚点；不得把查询中自行加的2024当来源。参考与预测都受未解时间限定影响。',False))
rows.append(('pkg_01d7f583e91dba','partial','unsupported','the male injects his sperm from the palpal bulbs','给交配时palpalbulbs输精，未给其位于pedipalps/前端或腿末的位置；预测器官功能部分有据，参考位置未建立。',False))
rows.append(('pkg_150fbd7233cf21','partial','label_ambiguous',['They are borne on the last segment of the pedipalps','epigyne"", on the underside of her abdomen'],'palpalbulb位置、输精、雌性epigyne都有原句；绝对说没有penis未直接见于来源。参考把pedipalp叫一条leg、题面把器官叫penis也有解剖术语歧义，保留而不改评分。',False))
rows.append(('pkg_29fce90556de6c','partial','label_ambiguous','They are borne on the last segment of the pedipalps','末节pedipalps上的palpalbulbs有据；预测括注tarsus未在本压缩包给出（不能借其他包句子）。参考的leg/penis是非严格解剖称谓，记录歧义。',False))
rows.append(('pkg_f9eb3a48ca90fc','partial','unsupported','the male injects his sperm from the palpal bulbs','只证实输精功能，未给pedipalp前端位置及绝对无penis断言；WebbedPenis为人类、SpiderMonkey亦非蜘蛛，未移用它们当目标解剖依据。',False))
for pkg in ['pkg_01d94b9c1f05e8','pkg_4afe1e9cd5546f','pkg_b40272e200ca74','pkg_b59483ccfd15dd']:
 rows.append((pkg,'unsupported','partial','She was the mother of Sultan Murad II','包内没有预测GülçiçekHatun，也没有识别SultanHatun丈夫的边。只给Emine是MuradII母亲，参考婆母链仍缺第一跳；其余Hatun人物不能因头衔相似串接。',False))
save(rows)
