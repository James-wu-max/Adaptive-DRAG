from save_audit_batch import save
rows=[
 ('pkg_6aaf6f9556fff1','partial','partial','too much magnesium or vitamin C or undigested lactose can produce osmotic diarrhea','有过量维C引起腹泻的机制，但没有橙子营养/剂量或食用量与该机制的连接，Yes仅部分支持。',False),
 ('pkg_c8746aaee500a1','partial','partial','Overconsumption of fruit juices may reduce nutrient intake compared to eating whole fruits, and may produce diarrhea','有果汁过量及果糖机制，橙汁出现在补液配方；但果汁不能无条件代替整橙，缺整橙/剂量前提，保留部分支持和适用范围限制。',False),
 ('pkg_ecfb19d587f2fb','unsupported','unsupported','Oranges, whose flavor may vary from sweet to sour, are commonly peeled and eaten fresh or squeezed for juice.','保留橙子吃法、过量饮食定义与药物性腹泻，没有橙子/营养过量导致腹泻的因果原句。',False),
 ('pkg_f86c4a9a9d7d8c','unsupported','unsupported','A simple oral rehydration therapy (ORS) can be made','主要是感染性腹泻与含橙汁补液治疗；治疗配方不支持过量橙子致病，亦不构成其反证。',False),
 ('pkg_1d06d2ceaed14c','partial','partial','Lil Wayne has four children.','子女人数4明确，但ZR1段只讲轮胎内饰，没有座位数，比较容量的必要前提缺失。',False),
 ('pkg_79e668f537ccaa','partial','partial','Lil Wayne has four children.','有4个孩子和ZR1内饰资料，但没有实际载客座位数，No仍依赖包外车型知识。',False),
 ('pkg_4479f21313d68e','partial','partial','His second child, Dwayne III, was born on October 22, 2008','只有部分Lil Wayne子女信息，其他段是Wayne Taylor赛车和Chevy Woods；未给ZR1座位数及全体子女人数。无证据把无关段已串成回答事实，故不机械记严重错实体。',False),
 ('pkg_de70db133a9f88','partial','partial',['Lil Wayne has four children.','a choice of 2 magnesium frame seats (GT seat or a Competition Sport seat'],'有子女人数；末段是Z06的两种座椅选项GT/Competition，不是ZR1载客席位数。不能把出现2 seats字符串当完整人数容量证明。',False),
 ('pkg_1990cc9a109d58','unsupported','partial','to 16-year-old Patricia Molly Clapton','年龄16与出生1945明确，但没有1945美国购烟法律；No不受直接支持，gold Yes也只具年龄前提，不判历史法规已经验证。',False),
 ('pkg_d651f808c11d5a','unsupported','partial','to 16-year-old Patricia Molly Clapton','有母亲年龄和家庭背景，没有该年美国法定购买年龄，无法从年龄独立决定能够合法购烟。',False),
 ('pkg_dbc90e2d104854','unsupported','partial',['to 16-year-old Patricia Molly Clapton','The purchasing age in the United States is 18 in 42 of the 50 states'],'有16岁及现代各州18–21岁规定，但无其适用于1945的依据；不能回填历史法规。No没有允许16岁购买的支持，gold的Yes也受时间范围限制。',False),
 ('pkg_ea72d34556897f','unsupported','unsupported','no legal consideration passes in these kinds of deals','私人合同的18岁不吸烟约定、Prince假烟及Todd Tiahrt与母亲年龄/1945美国购烟法律均无必要连接，正反答都无支持。',False),
]
save(rows)
