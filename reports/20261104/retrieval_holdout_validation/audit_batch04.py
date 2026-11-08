from save_audit_batch import save
rows=[]
for pkg in ['pkg_58b7edc7a948d5','pkg_c32e77a6065414','pkg_7c70379bedabca']:
 rows.append((pkg,'full','full',['son of Eliza and David Walker','In 1829, while living in Boston, Massachusetts'],'有Edward父David Walker与其1829在Boston发表指定作品的两跳原句，地点与年份对应，支持Boston,Massachusetts及goldBoston。',False))
rows.append(('pkg_775424acfed4c3','full','full','In 1829, while living in Boston, Massachusetts','指定作品完整名称与作者居住地点在同句；利用题目给定作品可直接定位Boston。包内没有独立Edward父子原句，故这里只确认答案支持，不宣称亲缘边也已单独核实。',False))
for pkg,quote in [('pkg_604031e7f06e50','a subsidiary of Lever Brothers which initially operated a soap factory at Angke, Jakarta'),('pkg_fc62f28421ac24','During the visit he met with J.Kitchen & Sons')]:
 rows.append((pkg,'unsupported','unsupported',quote,'印度尼西亚子公司/肥皂厂或澳大利亚J.Kitchen合并资料，没有Margarine Unie这个伙伴的原句；命中名称依赖包外知识。无关澳洲合并也不是印尼工厂事实证明。',False))
rows.append(('pkg_b4d082101804fe','full','full','which in 1930 merged with Dutch Margarine Unie to form the multi-national Unilever','同包明确Lever Brothers1930与Margarine Unie合并，并给UnileverIndonesia的Lever子公司背景，核心伙伴名称支持充分。未把“为创建印尼工厂”这种用途措辞另称已逐字证明。',False))
rows.append(('pkg_c9a80d8b569e50','abstention','unsupported','During the visit he met with J.Kitchen & Sons','拒答与本包未提供印尼工厂对应Margarine伙伴一致；不能拿澳洲J.Kitchen合并代替印尼关系，gold名称在本包缺失。',False))
for pkg in ['pkg_38f4377439f244','pkg_a93a019344ecc2','pkg_cc63a3993edc01']:
 rows.append((pkg,'label_ambiguous','label_ambiguous','raised in Bridgetown','原句明确Rihanna是Barbadian且长于Bridgetown，支持此人地点；但题目又说Rihanna是his girlfriend，目标人物身份冲突。保留问题/标签歧义，不直接当完整关系链。',False))
rows.append(('pkg_6aeeec63503713','unsupported','label_ambiguous','raised in Bridgetown','实际包只讲Rihanna长于Bridgetown，没有ChrisBrown或Tappahannock；预测地名不在证据中。题目男友/Barbadian描述冲突也使参考目标含糊，不据此判明确反证。',False))
save(rows)
