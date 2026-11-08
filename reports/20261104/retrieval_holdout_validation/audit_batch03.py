from save_audit_batch import save
rows=[]
for pkg,quote in [
 ('pkg_04502bb3c99464','a relative density (or specific gravity) less than 1 will float in water'),
 ('pkg_44e55d94a6f0be','Raw pear is 84% water, 15% carbohydrates'),
 ('pkg_8370498cf707f5','A substance with a relative density greater than 1 will sink.'),
 ('pkg_9568ffdd5cc1c5','Raw pear is 84% water, 15% carbohydrates')]:
 rows.append((pkg,'partial','partial',quote,'给梨成分/外观、浸泡或一般浮力规则，却没有整颗梨的体密度、含气体积或实际浮沉观察。84%含水量不能直接推出密度小于水，No未被完整证明。',False))
for pkg,quote in [
 ('pkg_98fb9ad1731c90','Egg binding occurs in animals, such as reptiles or birds'),
 ('pkg_99dd914cd8d1ca','is the use of surgery to deliver babies.'),
 ('pkg_d1b8ad0db87f7d','is the use of surgery to deliver babies.'),
 ('pkg_d65aee9c95aad6','is the use of surgery to deliver babies.')]:
 rows.append((pkg,'partial','partial',quote,'主要给人类剖宫产定义，未给鸭的繁殖方式与该术适用/排除关系。包含鸟类滞卵的包还提示手术与术语区别，不能把卵道手术自动等同或排除Caesarean，保留范围歧义。',False))
save(rows)
