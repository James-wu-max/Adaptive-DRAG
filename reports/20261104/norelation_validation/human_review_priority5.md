# 优先5题：真实人工确认材料

当前尚无逐题人工确认。下列是原问题、gold、原计分及完整前后原句；AI初审放在每题末尾，仅供对照。
真实审阅后，可填写gate_audit_human_reviewed.csv的人审列，或按ID、分类、事实/表述判断、原句依据在聊天逐题回复。文件名不表示已完成人审。

## 2wiki/dev_10150

Which country John, Duke Of Durazzo's father is from?

Gold：["Sicily, Kingdom of", "Regno di Napoli", "Kingdom of Sicily", "Kingdom of Naples"]

D：Italy；EM=0.0，F1=0.0

NoGate：Italy (the Kingdom of Naples)；EM=0.0，F1=0.8571428571428571

首次分叉控制轮：2；多耗token：2197

首个否决理由：{"available":true,"report":{"missing":["r2"],"pass":false,"paths":[{"pass":false,"reasons":{"r2":["unbound_variable:?c"]},"relations":["r1","r2"]}]},"source":"Exact frozen pure gate replay on logged pre-regroup retained sentences"}

### 分叉前NoGate实际所选完整原句
- [5] John, Duke of Durazzo（corpus=1599186，sentence=0）：John, Duke of Durazzo John of Gravina (1294 – 5 April 1336), Count of Gravina 1315–1336, Prince of Achaea 1318-1332, Duke of Durazzo 1332–1336 and ruler of the Kingdom of Albania (although he never used a royal title), was a younger son of Charles II of Naples and Maria of Hungary.
- [13] Charles II of Naples（corpus=11590184，sentence=0）：Charles II of Naples Charles II, also known as Charles the Lame (; ; 1254 – 5 May 1309), was King of Naples, Count of Provence and Forcalquier (1285–1309), Prince of Achaea (1285–1289), and Count of Anjou and Maine (1285–1290); he also styled himself King of Albania and claimed the Kingdom of Jerusalem from 1285.

### D最终完整原句
- [5] John, Duke of Durazzo（corpus=1599186，sentence=0）：John, Duke of Durazzo John of Gravina (1294 – 5 April 1336), Count of Gravina 1315–1336, Prince of Achaea 1318-1332, Duke of Durazzo 1332–1336 and ruler of the Kingdom of Albania (although he never used a royal title), was a younger son of Charles II of Naples and Maria of Hungary.
- [13] Charles II of Naples（corpus=11590184，sentence=0）：Charles II of Naples Charles II, also known as Charles the Lame (; ; 1254 – 5 May 1309), was King of Naples, Count of Provence and Forcalquier (1285–1309), Prince of Achaea (1285–1289), and Count of Anjou and Maine (1285–1290); he also styled himself King of Albania and claimed the Kingdom of Jerusalem from 1285.
- [14] Charles II of Naples（corpus=11590184，sentence=1）：He was the son of Charles I of Anjouone of the most powerful European monarchs in the second half of the 13th centuryand Beatrice of Provence.

### AI初审（未人工确认）
干预造成损害；追加一次country evidence检索后，只多保留Charles II之父Charles I的句子，没有补强历史国名。D从NoGate含Kingdom of Naples的答案变为仅Italy，F1由0.8571降到0；两者EM都为0。这是本轨迹的表述/粒度损害，不是EM正确转错或总体有害性证明。

### 你的人工判断（待填写）
- 具体否决在语义上是否成立？
- 最终是否真正补出题目所需事实？
- 计分变化是事实修复还是答案别名/粒度？
- 确认或修改分类，并注明原句ID。

## HotpotQA/dev_6759

Jacques Coghen is a direct ancestor to the spouse of which Belgian Queen?

Gold：["Queen Mathilde"]

D：Queen Mathilde；EM=1.0，F1=1.0

NoGate：Queen Paola；EM=0.0，F1=0.5

首次分叉控制轮：1；多耗token：5021

首个否决理由：{"available":true,"report":{"missing":["r1","r3"],"pass":false,"paths":[{"pass":false,"reasons":{"r1":["object_not_in_mapped_source"],"r3":["object_not_in_mapped_source"]},"relations":["r1","r2","r3"]}]},"source":"Exact frozen pure gate replay on logged pre-regroup retained sentences"}

### 分叉前NoGate实际所选完整原句
- [1] Jacques Coghen（corpus=264458，sentence=0）：Jacques Coghen Count Jacques Andres Coghen (31 October 1791 in Brussels – 15 May 1858 in Brussels) was the second Minister of Finance of the Kingdom of Belgium (1831-1832), and a direct ancestor of the current King, Philippe of Belgium.
- [6] Jacques Coghen（corpus=264469，sentence=0）：in turn was the father of Queen Paola.
- [7] Jacques Coghen（corpus=264469，sentence=1）：Through them, Coghen is a great-great-great grandfather of the current King of the Belgians, Phillipe.
- [18] Jacques Coghen（corpus=264468，sentence=6）：His daughter, Isabelle Coghen (1822-1891), married Theodore Mosselman du Chenoy.
- [19] Jacques Coghen（corpus=264468，sentence=7）：Their son, and thus one of his grandsons, was Fulco Ruffo di Calabria, who

### D最终完整原句
- [1] Jacques Coghen（corpus=264458，sentence=0）：Jacques Coghen Count Jacques Andres Coghen (31 October 1791 in Brussels – 15 May 1858 in Brussels) was the second Minister of Finance of the Kingdom of Belgium (1831-1832), and a direct ancestor of the current King, Philippe of Belgium.
- [6] Jacques Coghen（corpus=264469，sentence=0）：in turn was the father of Queen Paola.
- [18] Jacques Coghen（corpus=264468，sentence=6）：His daughter, Isabelle Coghen (1822-1891), married Theodore Mosselman du Chenoy.
- [19] Jacques Coghen（corpus=264468，sentence=7）：Their son, and thus one of his grandsons, was Fulco Ruffo di Calabria, who

### AI初审（未人工确认）
正确否决但未修复；D后续三轮均为pool重选，仅删除一条Philippe祖先句，没有新增Philippe与Mathilde配偶原句，最终仍MAX_CONTROL_CALLS。D裁判由Paola转Mathilde，产生一题真实身份EM改善，但正确配偶来自回答阶段知识，不能算证据链被门槛修复。

### 你的人工判断（待填写）
- 具体否决在语义上是否成立？
- 最终是否真正补出题目所需事实？
- 计分变化是事实修复还是答案别名/粒度？
- 确认或修改分类，并注明原句ID。

## HotpotQA/dev_7100

Edwyn Collins and Ian Gillan both have which profession in common?

Gold：["singer"]

D：singer；EM=1.0，F1=1.0

NoGate：singer (musician)；EM=0.0，F1=0.6666666666666666

首次分叉控制轮：1；多耗token：4224

首个否决理由：{"available":true,"report":{"missing":["r2"],"pass":false,"paths":[{"pass":false,"reasons":{"r2":["object_not_in_mapped_source"]},"relations":["r1","r2"]}]},"source":"Exact frozen pure gate replay on logged pre-regroup retained sentences"}

### 分叉前NoGate实际所选完整原句
- [6] Edwyn Collins（corpus=6191396，sentence=5）：Edwyn Collins Edwyn Stephen Collins (born 23 August 1959) is a Scottish musician, producer and record label owner
- [9] Edwyn Collins（corpus=6191378，sentence=2）：Collins has also worked as an illustrator, television actor, television producer and record producer.
- [19] Ian Gillan（corpus=10966926，sentence=3）：with Deep Purple with Black Sabbath with The Javelins with Ian Gillan Band & Gillan solo with WhoCares Citations Sources Further reading Ian Gillan Ian Gillan (born 19 August 1945) is an English singer and songwriter.

### D最终完整原句
- [6] Edwyn Collins（corpus=6191396，sentence=5）：Edwyn Collins Edwyn Stephen Collins (born 23 August 1959) is a Scottish musician, producer and record label owner
- [19] Ian Gillan（corpus=10966926，sentence=3）：with Deep Purple with Black Sabbath with The Javelins with Ian Gillan Band & Gillan solo with WhoCares Citations Sources Further reading Ian Gillan Ian Gillan (born 19 August 1945) is an English singer and songwriter.

### AI初审（未人工确认）
错误否决；D只删除Collins的illustrator句，反复池内重选，没有补Collins是singer的直接证据。最终singer相对NoGate的singer (musician)严格EM提高，属于输出范围变化，不能视为验证了两人共同singer的证据修复。

### 你的人工判断（待填写）
- 具体否决在语义上是否成立？
- 最终是否真正补出题目所需事实？
- 计分变化是事实修复还是答案别名/粒度？
- 确认或修改分类，并注明原句ID。

## TriviaQA/dev_3498

All or part of Eritrea, Somaliland, Tientsin, Libya, the Dodecanese Islands, Ethiopia and Albania were ruled by what country in 1942?

Gold：["Environment of Italy", "Italiën", "Subdivisions of Italy", "Republic of Italy", "ItalY", "ISO 3166-1:IT", "Etymology of Italy", "Itali", "Pollution in Italy", "Administrative divisions of Italy", "Austrian Empire (Italy)", "Italija", "Italie", "Italia", "Italian Republic", "Second Italian Republic", "Italy", "Italio", "Repubblica Italiana", "Itàlia", "The Italian republic"]

D：Italy；EM=1.0，F1=1.0

NoGate：Kingdom of Italy；EM=0.0，F1=0.6666666666666666

首次分叉控制轮：1；多耗token：5560

首个否决理由：{"available":true,"report":{"missing":["r5"],"pass":false,"paths":[{"pass":false,"reasons":{"r5":["object_not_in_mapped_source"]},"relations":["r1","r2","r3","r4","r5","r6"]}]},"source":"Exact frozen pure gate replay on logged pre-regroup retained sentences"}

### 分叉前NoGate实际所选完整原句
- [1] Kingdom of Italy（corpus=18348421，sentence=0）：end of World War II through colonies, protectorates, military occupations and puppet states.
- [2] Kingdom of Italy（corpus=18348421，sentence=1）：These included Eritrea, Italian Somaliland, Libya, Ethiopia (occupied by Italy from 1936 to 1941), Albania, British Somaliland, Greece (occupied in World War II), Tunisia, Croatia (Italian and German client state in World War II), Kosovo (occupied in World War II), Montenegro (occupied in World War II) and a 46-hectare concession from China in Tientsin (see Italian concession in Tianjin).

### D最终完整原句
- [1] Kingdom of Italy（corpus=18348421，sentence=0）：end of World War II through colonies, protectorates, military occupations and puppet states.
- [2] Kingdom of Italy（corpus=18348421，sentence=1）：These included Eritrea, Italian Somaliland, Libya, Ethiopia (occupied by Italy from 1936 to 1941), Albania, British Somaliland, Greece (occupied in World War II), Tunisia, Croatia (Italian and German client state in World War II), Kosovo (occupied in World War II), Montenegro (occupied in World War II) and a 46-hectare concession from China in Tientsin (see Italian concession in Tianjin).
- [8] Italian Empire（corpus=2632030，sentence=2）：In Albania, Yugoslavia, the Dodecanese, and other territories still held by the Italians, German military forces successfully attacked their former Italian allies and ended Italy's rule.
- [10] Italian Empire（corpus=2632030，sentence=4）：In China, the Imperial Japanese Army occupied Italy's concession in Tientsin after getting news of the armistice.

### AI初审（未人工确认）
有效修复；D池内重选补入[8]Italian Empire关于Dodecanese仍由Italians控制及后来德国终结统治的句子，局部关系支持增强。但计划遗漏Ethiopia，初句写其占领止于1941，1942全条件仍不充分。Italy比Kingdom of Italy的EM改善主要是gold别名范围，不是新增事实正确性的证明。

### 你的人工判断（待填写）
- 具体否决在语义上是否成立？
- 最终是否真正补出题目所需事实？
- 计分变化是事实修复还是答案别名/粒度？
- 确认或修改分类，并注明原句ID。

## TriviaQA/dev_8548

What company, the largest manufacturer of bb guns in the world, is famous for the Red Ryder line of lever action air rifles?

Gold：["Daisy (film)", "Daisy (flower)", "Daisy", "Daisy (album)", "Daisy (disambiguation)", "Daisies"]

D：Daisy Outdoor Products；EM=0.0，F1=0.5

NoGate：Daisy Outdoor Products (Daisy)；EM=0.0，F1=0.4

首次分叉控制轮：1；多耗token：5256

首个否决理由：{"available":true,"report":{"missing":["r2"],"pass":false,"paths":[{"pass":false,"reasons":{"r2":["object_not_in_mapped_source"]},"relations":["r1","r2"]}]},"source":"Exact frozen pure gate replay on logged pre-regroup retained sentences"}

### 分叉前NoGate实际所选完整原句
- [7] BB gun（corpus=10801902，sentence=6）：One of the most famous BB guns is the Red Ryder BB Gun by Daisy Outdoor Products, modeled after the Winchester lever-action rifle.
- [12] Daisy Outdoor Products（corpus=16973615，sentence=3）：Daisy is best known for their inexpensive youth BB guns, modeled after lever-action rifles.
- [13] Daisy Outdoor Products（corpus=16973615，sentence=4）：Perhaps the most famous of these is the Red Ryder model, which is still in production today, despite the fact that the Red Ryder comic strip was canceled in

### D最终完整原句
- [7] BB gun（corpus=10801902，sentence=6）：One of the most famous BB guns is the Red Ryder BB Gun by Daisy Outdoor Products, modeled after the Winchester lever-action rifle.
- [12] Daisy Outdoor Products（corpus=16973615，sentence=3）：Daisy is best known for their inexpensive youth BB guns, modeled after lever-action rifles.
- [13] Daisy Outdoor Products（corpus=16973615，sentence=4）：Perhaps the most famous of these is the Red Ryder model, which is still in production today, despite the fact that the Red Ryder comic strip was canceled in
- [19] Daisy Outdoor Products（corpus=8091094，sentence=1）：Their Red Ryder BB Gun is perhaps the best known and longest production item, which has been featured in many TV shows and movies since its introduction in the 1930s.
- [23] Daisy Outdoor Products（corpus=8091093，sentence=0）：Daisy Outdoor Products Daisy Outdoor Products (known primarily as Daisy) is an American airgun manufacturer known particularly for their lines of BB guns.

### AI初审（未人工确认）
正确否决但未修复；D后续加入更多Red Ryder和Daisy全称/别名句，仍无world largest支持。Daisy Outdoor Products相对NoGate附加(Daisy)只改变F1分词长度，两者EM均0且指同一厂商，增加5256 token不代表关系补齐。

### 你的人工判断（待填写）
- 具体否决在语义上是否成立？
- 最终是否真正补出题目所需事实？
- 计分变化是事实修复还是答案别名/粒度？
- 确认或修改分类，并注明原句ID。
