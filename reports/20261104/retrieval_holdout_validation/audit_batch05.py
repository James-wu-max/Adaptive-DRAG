from save_audit_batch import save
rows=[
 ('pkg_29d81001d5ff3c','unsupported','partial',['It was originally developed by Verifone.','McDonald\'s alone deployed Speedpass in over 400 Chicago area restaurants.'],'开发者Verifone和部署条件明确，但没有其总部，Purchase,NewYork无来源。参考地点链只到公司识别，未闭合总部边。',False),
 ('pkg_5c647e7655d76a','unsupported','partial',['It was originally developed by Verifone.','The former Mobil headquarters in Fairfax County, Virginia'],'把引入者Mobil的总部当开发者Verifone总部；中间检索query把creator改为Mobil只是错误假设，不能当文档事实。属于角色替换，不扩张为预设的严重同名或明确原句反证。',False),
 ('pkg_c9b8ed8f7e8a0d','unsupported','unsupported','mHUB is an innovation center','只有Chicago公司、mHUB与Peapod背景，无Speedpass开发者与其总部，Purchase预测没有支持，SanJose参考亦无依据。',False),
 ('pkg_fae5c358d4ecb5','full','full',['It was originally developed by Verifone.','headquartered in San Jose, California'],'Speedpass开发者Verifone与总部SanJose,California同时给出，两跳和问题部署条件均吻合。',False),
 ('pkg_2669994c5e0090','full','full',["is Wales' first offshore wind farm",'Situated in Liverpool Bay'],'同包NorthHoyle首个威尔士海上风场与LiverpoolBay直接对应，另有LiverpoolBay在IrishSea的背景，支持完整答案。',False),
 ('pkg_32785ef57db3ee','full','full',["is Wales' first offshore wind farm",'Situated in Liverpool Bay'],'追加检索到NorthHoyle及其LiverpoolBay地点，目标限定与答案均对应，原先其他风场背景不影响此直接依据。',False),
 ('pkg_79f64520aea55e','partial','partial','Burbo Flats in Liverpool Bay','地点只来自BurboBank，未给它是Wales首个风场，亦无NorthHoyle。因此同一湾名命中不代表完成目标风场识别。',False),
 ('pkg_865cdce3b5e1d9','full','full',["is Wales' first offshore wind farm",'Situated in Liverpool Bay'],'首个威尔士海上风场NorthHoyle与LiverpoolBay相邻原句直接对应，足以回答湾名。',False),
 ('pkg_66ae460f623fc9','full','full','is a Japanese rock band, formed in Fujioka, Gunma in 1983.','追加Buck-Tick自身原句，城市Fujioka、县Gunma及日本属性均明确，不依赖最初DeerTick/Hayden无关段。',False),
 ('pkg_dae79953f6fe63','full','full','is a Japanese rock band, formed in Fujioka, Gunma in 1983.','日本这个较粗答案有支持；同包也明确Fujioka/Gunma，故参考地点亦充分。支持充分与回答粒度是否命中EM分开判断。',False),
 ('pkg_e8e68bd9bb0be6','unsupported','unsupported','Doc 1(Title: "Deer Tick (band)")','包内是DeerTick与Hayden资料，没有Buck-Tick产地。正确具体地名仍属包外知识，不能把相似乐队名当同一实体；未在预测中明示这种错连，不自动记严重项。',False),
 ('pkg_fa10f57d0713df','full','full','is a Japanese rock band, formed in Fujioka, Gunma in 1983.','Buck-Tick原句直接给日本与Fujioka/Gunma，支持完整预测及参考答案。',False),
]
save(rows)
