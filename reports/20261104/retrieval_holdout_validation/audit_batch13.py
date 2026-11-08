from save_audit_batch import save
rows=[]
for pkg,quote in [('pkg_27c658b051da76','Martin Bashir'),('pkg_78d15bbbdebcbc','Martin Bashir'),('pkg_87668406f0c084','Martin Bashir'),('pkg_f7ce27d93fa19b','Bashir Copti')]:
 rows.append((pkg,'abstention','unsupported',quote,'实际文档为其他Bashir或Mohieddin，没有两位目标的完整身份/出生日期，拒答与证据缺口一致。HarisBashir参考也没有必要比较证据，不把同姓人物出生日期拿来代填。',False))
rows.append(('pkg_0b9deb4dcb9740','abstention','unsupported','is a 2007 French drama film directed by André Téchiné','只确定导演并混有别片TheWitness，没有Cahiers或工作地点，拒答合理；参考工作关系没有支持。',False))
rows.append(('pkg_1a3ef6ca21b088','partial','unsupported','is a French screenwriter and film director.','电影导演身份与职业有据，但LaFémis/Paris关联未在实际包中，长预测不能全判支持；Cahiers参考也不在该包。',False))
for pkg in ['pkg_e5eb6e804a504d','pkg_fa96d347177bf1']:
 rows.append((pkg,'abstention','partial','French film critics associated with ""Cahiers du cinéma""','实际输出拒绝推断当前雇主，同时准确给出历史Cahiers评论人关联。资料支持历史关系，但associatedwith不等于当前受雇，题面现在时与参考口径仍有范围缺口；拒答不混成事实错误。',False))
for pkg in ['pkg_056e81cda551eb','pkg_e5cf685ddc6e79']:
 rows.append((pkg,'partial','label_ambiguous',['on October 22, 2012.','a 2005 UPN reality show'],'Backseat2012明确，另一个2005是电视节目R UTheGirl，相关歌曲名为IBet且发行句被截断。不能将节目年份自动当歌曲发行日期；参考将节目名与歌曲列为别名有实体类别歧义。',False))
rows.append(('pkg_add286919603d5','unsupported','unsupported','""Backseat"" is a song written and recorded by American hip hop duo New Boyz','只有BackseatFreestyle及另一首Backseat资料，未给R UTheGirl或IBet的时间，不能完成比较。',False))
rows.append(('pkg_bcac47fedc15c3','label_ambiguous','label_ambiguous',["\"\"I Bet\"\" was released to radio and iTunes on October 4, 2005",'on October 22, 2012.'],'确实给IBet歌曲2005与BackseatFreestyle2012，可在明确把节目名作为IBet代称时比较；但字面R UTheGirl是电视系列，不是歌。保留题目与参考实体类别歧义，不无说明宣称两首同名歌的链完整。',False))
save(rows)
