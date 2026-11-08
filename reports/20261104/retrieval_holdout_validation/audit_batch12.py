from save_audit_batch import save
rows=[]
for pkg in ['pkg_083576f0d467f6','pkg_4e82a97bc4356b','pkg_9f599bfd848817']:
 rows.append((pkg,'partial','partial',['son of Heinrich von Cocceji','was a German jurist from Bremen'],'父亲Heinrich与fromBremen来源有据，但from不逐字等同出生地，未给borninBremen；保留出生属性的证据强度限制，不拿工作城市Heidelberg作出生事实。',False))
rows.append(('pkg_4618b18807c00f','unsupported','partial',['He was the son of Heinrich von Cocceji.','Cocceji was born in Heidelberg.'],'连续两句在Samuel传记中：前者指其父Heinrich，后者主语仍是Samuel。把儿子出生地接到父亲问题是同姓父子角色错层的严重证据错接；这里不声称已外部证明父亲不可能也生于该城。',True))
rows.append(('pkg_9ae0fe6dda9c50','abstention','unsupported','The Mission (1986 film)','包内反复只找到1986的TheMission和1984的TheNinjaMission，拒绝为1983目标给导演国籍合理；Iran参考无目标年份导演依据。',False))
for pkg in ['pkg_b2751b543bcfbe','pkg_c15c56a792f780','pkg_e3bf859d32497f']:
 rows.append((pkg,'unsupported','unsupported','The Mission (1986 film)','实际发送的是1986而非1983同名影片，Iranian没有目标导演原句。RolandJoffe的English-French也是不同年份人物关系，不能当1983目标国籍的直接反证或支持。',False))
for pkg in ['pkg_3197c99839a1d1','pkg_4022d689292859']:
 rows.append((pkg,'full','unsupported',['written and directed by Ben Cura','is a British film, television and theatre actor and director.'],'影片导演与本人British国籍描述直接对应。参考Argentina未在本包获得国籍依据；没有据British就断言排除一切双国籍。',False))
rows.append(('pkg_62e94e17dcf6ce','partial','unsupported','Creditors is a British drama film written and directed by Ben Cura','只给影片英国制作及导演姓名，没有导演本人国籍，不能把作品国别等同个人国籍；British预测仅部分支持，Argentina参考亦未建立。',False))
rows.append(('pkg_eb5cb4f7ead6fc','full','partial',['is a British film, television and theatre actor and director.','was born in Buenos Aires'],'导演BenCura及本人British描述明确。参考Argentina只有出生城市/阿根廷父亲等相关背景，不直接证明其个人国籍；出生地与国籍/双国籍口径不同，保留标签限制。',False))
save(rows)
