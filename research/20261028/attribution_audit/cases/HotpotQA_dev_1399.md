# HotpotQA/dev_1399

- 队列：Original_correct_D_wrong
- 审阅：当前助手逐题语义核查，非独立人工/盲审标注。
- 主要可观察问题：证据可支持答案，但回答读错/改错
- 判读信心：high
- 备注：包中明确给Pocahontas版本1994和Born in China 2016，两者支持before；裁判Yes后改No。取回另一个Pocahontas版本及人物传记造成混杂，但现有两个年份本身不支持No。
- 可并存标记：moderator_regression, entity_version_confusion

## 问题与标注

问题：Was Pocahontas made before Born in China?

参考答案（仅离线评分/审阅）：["yes"]

| 方法 | 最终答案 | EM | F1 | 检索次数 | 总token |
|---|---|---|---|---|---|
| Original | Yes | 1.0 | 1.000000 | 1 | 10775 |
| A | No | 0.0 | 0.000000 | 4 | 14448 |
| B | Yes | 1.0 | 1.000000 | 4 | 15438 |
| C900 | Yes | 1.0 | 1.000000 | 1 | 6575 |
| D | No | 0.0 | 0.000000 | 2 | 9427 |

## D裁判逐轮输出

| 轮次（0起） | 提取后的答案 | EM | F1 |
|---|---|---|---|
| 0 | Yes | 1.0 | 1.000000 |
| 1 | No | 0.0 | 0.000000 |
| 2 | No | 0.0 | 0.000000 |

## D实际保留证据

状态：sufficient

- E1，Born in China，corpus_index=15078875，sentence_id=0：Born in China Born in China (我們誕生在中國) is a 2016 nature documentary film directed by Lu Chuan.
- E2，Pocahontas (1994 film)，corpus_index=17320185，sentence_id=0：Pocahontas (1994 film) Pocahontas is a 45-minute direct-to-video animated film produced by Jetlag Productions.
- E3，Pocahontas，corpus_index=20475385，sentence_id=0：Thomas Rolfe, who was born in January 1615.
- E4，Pocahontas (1994 film)，corpus_index=17320185，sentence_id=1：It was distributed by GoodTimes Home Video and originally released on October 19, 1994.
- E5，Born in China，corpus_index=15078875，sentence_id=1：A co-production between Disneynature and Shanghai Media Group, the film was released in China on August 12, 2016 and in the United States on April 21, 2017, one day before Earth Day.
- E6，Pocahontas (1994 film)，corpus_index=17320185，sentence_id=2：The film was produced by Mark Taylor and directed by Toshiyuki Hiruma.
- E7，Pocahontas，corpus_index=20475385，sentence_id=1：The following year, Thomas' parents travelled to London.
- E8，Pocahontas，corpus_index=20475385，sentence_id=5：In 1907, Pocahontas became the first Native American to be honored on a US stamp.

## D实际取回的前三篇原文（按各次查询累积列出）

### 原文1，corpus_index=15078875

"Born in China"
Born in China Born in China (我們誕生在中國) is a 2016 nature documentary film directed by Lu Chuan. A co-production between Disneynature and Shanghai Media Group, the film was released in China on August 12, 2016 and in the United States on April 21, 2017, one day before Earth Day. The film focuses on a female snow leopard named Dawa and her cubs, a young golden snub-nosed monkey named Tao Tao, a female giant panda named Ya Ya along with her daughter Mei Mei, and a herd of chiru. The American release of the film is narrated by John Krasinski and

### 原文2，corpus_index=17320185

"Pocahontas (1994 film)"
Pocahontas (1994 film) Pocahontas is a 45-minute direct-to-video animated film produced by Jetlag Productions. It was distributed by GoodTimes Home Video and originally released on October 19, 1994. The film was produced by Mark Taylor and directed by Toshiyuki Hiruma. Writer Jack Olesker adapted the script from stories about the young Alogonquian maiden Pocahontas. The film was re-released on DVD on August 6, 2002 by GoodTimes Entertainment as part of their extensive ""Collectible Classics"" line that included the works of other animation companies such as Golden Films and Blye Migicovsky Productions. Pocahontas is the only daughter of the Algonquian chief

### 原文3，corpus_index=20475385

Pocahontas
Thomas Rolfe, who was born in January 1615. The following year, Thomas' parents travelled to London. Pocahontas and her father, Chief Powhatan, have many notable descendants, including Edith Bolling Galt Wilson, Woodrow Wilson's wife; American Western actor Glenn Strange, Las Vegas entertainer Wayne Newton as well as members of the First Families of Virginia, including George Wythe Randolph, Admiral Richard E. Byrd, and Virginia Governor Harry F. Byrd. In 1907, Pocahontas became the first Native American to be honored on a US stamp. She was a member of the inaugural class of Virginia Women in History in 2000. In July

### 原文4，corpus_index=5620615

"Pocahontas (1995 film)"
Club. It featured brand-new cover art, and, for the first time, a digital copy download of the film alongside the physical release. Timed with Pocahontas' 400th birthday, ""Pocahontas"" had a limited release in North America on June 16, 1995, playing in only six selected theaters. The film grossed nearly $2.7 million during its first weekend, standing at the eighth place in the box office ranking. The wide release followed on June 24, 1995, in 2,596 screens. Studio estimates initially anticipated ""Pocahontas"" earning $30.5 million, ranking first and beating out the previous box office champion ""Batman Forever"" (1995). The figure was

### 原文5，corpus_index=894529

"Pocahontas (franchise)"
has been controversial. Despite Disney's claims that the ""Pocahontas"" franchise was meant to counter prejudice and create cooperation, critics have argued that the storyline contains unacceptable historical inaccuracies. Critics say the franchise contains harmful stereotypes, overlooks real history, and overshadows the opportunity for real Native American women to be represented in a fair way. The asterisk (*) means that some characters are either mentioned or made cameos. Pocahontas (franchise) Pocahontas is a Disney media franchise that commenced in 1995 with the theatrical release of ""Pocahontas"". ""Pocahontas"" is a 1995 American animated musical romance-drama film and is the 33rd Disney animated

### 原文6，corpus_index=8361150

"Pocahontas (franchise)"
Pocahontas (franchise) Pocahontas is a Disney media franchise that commenced in 1995 with the theatrical release of ""Pocahontas"". ""Pocahontas"" is a 1995 American animated musical romance-drama film and is the 33rd Disney animated feature film. It was produced by Walt Disney Animation Studios and had a limited release to theaters on June 23, 1995 by Walt Disney Pictures. It belongs to the era known as the Disney Renaissance, from 1989 to 1999 ""Pocahontas II: Journey to a New World"" is a 1998 straight-to-video sequel to the 1995 Disney film ""Pocahontas"". The sequel focuses on Pocahontas' journey to London, England with

## 离线数据集事实/支持标注

以下是原数据集提供的辅助标注，没有进入任何新在线查询或生成；这些标注本身也可能不完整，不能替代逐句判断。

- {"title": "Pocahontas (1995 film)", "sentence_index": 0, "annotation_text": null}
- {"title": "Born in China", "sentence_index": 0, "annotation_text": null}

## D候选池与Original支持片段

候选片段可能仅有答案词/同名标题，不能据词面出现认定关系完整。

### D Top20

- Born in China："Born in China"
Born in China Born in China (我們誕生在中國) is a 2016 nature documentary film directed by Lu Chuan. A co-production between Disneynature and Shanghai Media Group, the film was released in China on August 12, 2016 and in the United States on April 21, 2017, one day before Earth Day. The film focuses on a female snow leopard named Dawa and her cubs, a young golden snub-nosed monkey named Tao Tao, a female giant panda named Ya Ya along with her daughter Mei Mei, and a herd of chiru. The American release of the film is narrated by John Krasinski and
- Pocahontas (1995 film)："Pocahontas (1995 film)"
Pocahontas (1995 film) Pocahontas is a 1995 American animated musical romantic drama film produced by Walt Disney Feature Animation for Walt Disney Pictures. The 33rd Disney animated feature film, it was directed by Mike Gabriel and Eric Goldberg and is loosely based on the life of the Native American woman of the same name. It portrays a fictionalized account of her historical encounter with Englishman John Smith and the Jamestown settlers that arrived from the Virginia Company. The voice cast stars Irene Bedard and Mel Gibson as Pocahontas and Smith, respectively, with David Ogden Stiers, Russell Means, Christian Bale, Billy
### Original实际证据

- Born in China："Born in China"
Born in China Born in China (我們誕生在中國) is a 2016 nature documentary film directed by Lu Chuan. A co-production between Disneynature and Shanghai Media Group, the film was released in China on August 12, 2016 and in the United States on April 21, 2017, one day before Earth Day. The film focuses on a female snow leopard named Dawa and her cubs, a young golden snub-nosed monkey named Tao Tao, a female giant panda named Ya Ya along with her daughter Mei Mei, and a herd of chiru. The American release of the film is narrated by John Krasinski and

## 输入记录及SHA256

- Original：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Original_DRAG/HotpotQA_dev_1399.json`；SHA256 `5e839ba43d77cb6e88e079bae7ed766fdde068f66f61f21409f82e85fb882dba`。
- C900：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_C900/HotpotQA_dev_1399.json`；SHA256 `36d71205c4f870ad1cb0d1f86e7a88e2fc9ad03f1407449aaf8188b9ef3265b6`。
- D：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_D900/HotpotQA_dev_1399.json`；SHA256 `f23d86c8329fab61464508a50336db26cb70007f1f78a77443f9d4cc8aa74cf2`。
