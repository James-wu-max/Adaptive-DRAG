# 真实人工审阅材料（尚无人审确认）

本文件保留AI非盲初审，仅供真实人工独立核对。先审5题计分变化，再审其余25题。请在gate_audit_human_reviewed.csv中填写human_confirmed、human_reviewer、human_reviewed_at、human_classification、human_evidence_basis和human_confirmation_source；不同意AI初审也可确认已审，并写实际分类及理由。文件名不表示已完成人审。

## 优先5题

### 2wiki/dev_10150

Which country John, Duke Of Durazzo's father is from?

D: Italy；NoGate: Italy (the Kingdom of Naples)

AI初审（待核）：干预造成损害；追加一次country evidence检索后，只多保留Charles II之父Charles I的句子，没有补强历史国名。D从NoGate含Kingdom of Naples的答案变为仅Italy，F1由0.8571降到0；两者EM都为0。这是本轨迹的表述/粒度损害，不是EM正确转错或总体有害性证明。

分叉前原句：
- [5] John, Duke of Durazzo: John, Duke of Durazzo John of Gravina (1294 – 5 April 1336), Count of Gravina 1315–1336, Prince of Achaea 1318-1332, Duke of Durazzo 1332–1336 and ruler of the Kingdom of Albania (although he never used a royal title), was a younger son of Charles II of Naples and Maria of Hungary.
- [13] Charles II of Naples: Charles II of Naples Charles II, also known as Charles the Lame (; ; 1254 – 5 May 1309), was King of Naples, Count of Provence and Forcalquier (1285–1309), Prince of Achaea (1285–1289), and Count of Anjou and Maine (1285–1290); he also styled himself King of Albania and claimed the Kingdom of Jerusalem from 1285.

D最终原句：
- [5] John, Duke of Durazzo: John, Duke of Durazzo John of Gravina (1294 – 5 April 1336), Count of Gravina 1315–1336, Prince of Achaea 1318-1332, Duke of Durazzo 1332–1336 and ruler of the Kingdom of Albania (although he never used a royal title), was a younger son of Charles II of Naples and Maria of Hungary.
- [13] Charles II of Naples: Charles II of Naples Charles II, also known as Charles the Lame (; ; 1254 – 5 May 1309), was King of Naples, Count of Provence and Forcalquier (1285–1309), Prince of Achaea (1285–1289), and Count of Anjou and Maine (1285–1290); he also styled himself King of Albania and claimed the Kingdom of Jerusalem from 1285.
- [14] Charles II of Naples: He was the son of Charles I of Anjouone of the most powerful European monarchs in the second half of the 13th centuryand Beatrice of Provence.

请判断：具体否决是否正确？真正缺口是否被原句补齐？计分变化属于事实修复还是命名/范围变化？

### HotpotQA/dev_6759

Jacques Coghen is a direct ancestor to the spouse of which Belgian Queen?

D: Queen Mathilde；NoGate: Queen Paola

AI初审（待核）：正确否决但未修复；D后续三轮均为pool重选，仅删除一条Philippe祖先句，没有新增Philippe与Mathilde配偶原句，最终仍MAX_CONTROL_CALLS。D裁判由Paola转Mathilde，产生一题真实身份EM改善，但正确配偶来自回答阶段知识，不能算证据链被门槛修复。

分叉前原句：
- [1] Jacques Coghen: Jacques Coghen Count Jacques Andres Coghen (31 October 1791 in Brussels – 15 May 1858 in Brussels) was the second Minister of Finance of the Kingdom of Belgium (1831-1832), and a direct ancestor of the current King, Philippe of Belgium.
- [6] Jacques Coghen: in turn was the father of Queen Paola.
- [7] Jacques Coghen: Through them, Coghen is a great-great-great grandfather of the current King of the Belgians, Phillipe.
- [18] Jacques Coghen: His daughter, Isabelle Coghen (1822-1891), married Theodore Mosselman du Chenoy.
- [19] Jacques Coghen: Their son, and thus one of his grandsons, was Fulco Ruffo di Calabria, who

D最终原句：
- [1] Jacques Coghen: Jacques Coghen Count Jacques Andres Coghen (31 October 1791 in Brussels – 15 May 1858 in Brussels) was the second Minister of Finance of the Kingdom of Belgium (1831-1832), and a direct ancestor of the current King, Philippe of Belgium.
- [6] Jacques Coghen: in turn was the father of Queen Paola.
- [18] Jacques Coghen: His daughter, Isabelle Coghen (1822-1891), married Theodore Mosselman du Chenoy.
- [19] Jacques Coghen: Their son, and thus one of his grandsons, was Fulco Ruffo di Calabria, who

请判断：具体否决是否正确？真正缺口是否被原句补齐？计分变化属于事实修复还是命名/范围变化？

### HotpotQA/dev_7100

Edwyn Collins and Ian Gillan both have which profession in common?

D: singer；NoGate: singer (musician)

AI初审（待核）：错误否决；D只删除Collins的illustrator句，反复池内重选，没有补Collins是singer的直接证据。最终singer相对NoGate的singer (musician)严格EM提高，属于输出范围变化，不能视为验证了两人共同singer的证据修复。

分叉前原句：
- [6] Edwyn Collins: Edwyn Collins Edwyn Stephen Collins (born 23 August 1959) is a Scottish musician, producer and record label owner
- [9] Edwyn Collins: Collins has also worked as an illustrator, television actor, television producer and record producer.
- [19] Ian Gillan: with Deep Purple with Black Sabbath with The Javelins with Ian Gillan Band & Gillan solo with WhoCares Citations Sources Further reading Ian Gillan Ian Gillan (born 19 August 1945) is an English singer and songwriter.

D最终原句：
- [6] Edwyn Collins: Edwyn Collins Edwyn Stephen Collins (born 23 August 1959) is a Scottish musician, producer and record label owner
- [19] Ian Gillan: with Deep Purple with Black Sabbath with The Javelins with Ian Gillan Band & Gillan solo with WhoCares Citations Sources Further reading Ian Gillan Ian Gillan (born 19 August 1945) is an English singer and songwriter.

请判断：具体否决是否正确？真正缺口是否被原句补齐？计分变化属于事实修复还是命名/范围变化？

### TriviaQA/dev_3498

All or part of Eritrea, Somaliland, Tientsin, Libya, the Dodecanese Islands, Ethiopia and Albania were ruled by what country in 1942?

D: Italy；NoGate: Kingdom of Italy

AI初审（待核）：有效修复；D池内重选补入[8]Italian Empire关于Dodecanese仍由Italians控制及后来德国终结统治的句子，局部关系支持增强。但计划遗漏Ethiopia，初句写其占领止于1941，1942全条件仍不充分。Italy比Kingdom of Italy的EM改善主要是gold别名范围，不是新增事实正确性的证明。

分叉前原句：
- [1] Kingdom of Italy: end of World War II through colonies, protectorates, military occupations and puppet states.
- [2] Kingdom of Italy: These included Eritrea, Italian Somaliland, Libya, Ethiopia (occupied by Italy from 1936 to 1941), Albania, British Somaliland, Greece (occupied in World War II), Tunisia, Croatia (Italian and German client state in World War II), Kosovo (occupied in World War II), Montenegro (occupied in World War II) and a 46-hectare concession from China in Tientsin (see Italian concession in Tianjin).

D最终原句：
- [2] Kingdom of Italy: These included Eritrea, Italian Somaliland, Libya, Ethiopia (occupied by Italy from 1936 to 1941), Albania, British Somaliland, Greece (occupied in World War II), Tunisia, Croatia (Italian and German client state in World War II), Kosovo (occupied in World War II), Montenegro (occupied in World War II) and a 46-hectare concession from China in Tientsin (see Italian concession in Tianjin).
- [8] Italian Empire: In Albania, Yugoslavia, the Dodecanese, and other territories still held by the Italians, German military forces successfully attacked their former Italian allies and ended Italy's rule.
- [10] Italian Empire: In China, the Imperial Japanese Army occupied Italy's concession in Tientsin after getting news of the armistice.

请判断：具体否决是否正确？真正缺口是否被原句补齐？计分变化属于事实修复还是命名/范围变化？

### TriviaQA/dev_8548

What company, the largest manufacturer of bb guns in the world, is famous for the Red Ryder line of lever action air rifles?

D: Daisy Outdoor Products；NoGate: Daisy Outdoor Products (Daisy)

AI初审（待核）：正确否决但未修复；D后续加入更多Red Ryder和Daisy全称/别名句，仍无world largest支持。Daisy Outdoor Products相对NoGate附加(Daisy)只改变F1分词长度，两者EM均0且指同一厂商，增加5256 token不代表关系补齐。

分叉前原句：
- [7] BB gun: One of the most famous BB guns is the Red Ryder BB Gun by Daisy Outdoor Products, modeled after the Winchester lever-action rifle.
- [12] Daisy Outdoor Products: Daisy is best known for their inexpensive youth BB guns, modeled after lever-action rifles.
- [13] Daisy Outdoor Products: Perhaps the most famous of these is the Red Ryder model, which is still in production today, despite the fact that the Red Ryder comic strip was canceled in

D最终原句：
- [7] BB gun: One of the most famous BB guns is the Red Ryder BB Gun by Daisy Outdoor Products, modeled after the Winchester lever-action rifle.
- [19] Daisy Outdoor Products: Their Red Ryder BB Gun is perhaps the best known and longest production item, which has been featured in many TV shows and movies since its introduction in the 1930s.
- [23] Daisy Outdoor Products: Daisy Outdoor Products Daisy Outdoor Products (known primarily as Daisy) is an American airgun manufacturer known particularly for their lines of BB guns.

请判断：具体否决是否正确？真正缺口是否被原句补齐？计分变化属于事实修复还是命名/范围变化？
