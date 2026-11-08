from save_audit_batch import save
rows=[]
for pkg in ['pkg_239f61c712a2ae','pkg_bd487f4f104a89']:
 rows.append((pkg,'full','full',['is the head electrician','under the direction of the Director of Photography','The gaffer\'s assistant is the best boy.'],'完整段给电工主管、照明计划、资源管理、DOP/LD分工、助手和CLT署名，长预测的实质断言均可核对，参考电工也有据。',False))
rows.append(('pkg_ab0648e2e74ad9','full','full',['is the head electrician','execution (and sometimes the design) of the lighting plan'],'预测只含电工主管/带领电工照明团队及执行或帮助设计照明计划，与head electrician定义和CLT署名一致，不要求包外DOP关系。',False))
rows.append(('pkg_c760143dfaf0b6','partial','full','is the head electrician','电工主管、照明设计、bestboy与CLT有据，但预测还说under the director of photography，这条上下级边被当前压缩包遗漏，整个预测仅部分支持；参考核心Electrician充分。',False))
for pkg in ['pkg_25804453e371e9','pkg_25d3ac47736944','pkg_8fca985880e9d3','pkg_ebdb8c2d2bc457']:
 rows.append((pkg,'partial','partial','ridden by Frankie Dettori','实际给2015凯旋门赛Arc的骑师与GoldenHorn曾赢Epsom，或2007首次Derby；同一马不同赛事骑师不可直接互换，缺2015Epsom由他执缰且为第二次的原句。Full追加query也不作为事实。',False))
for pkg in ['pkg_0606517b29149c','pkg_1ca8ba7a9b1c1b','pkg_c9e0efc44ae038','pkg_f21d267fb318e2']:
 rows.append((pkg,'full','full','near present-day Hillah, Babil province, in Iraq.','文档直接把空中花园古代位置对应现代Iraq，且题问would have been所在国，不需证明遗址真实存在，充分支持。',False))
save(rows)
