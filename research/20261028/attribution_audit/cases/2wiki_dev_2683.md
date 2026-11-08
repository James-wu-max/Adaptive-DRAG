# 2wiki/dev_2683

- 队列：Original_correct_D_wrong
- 审阅：当前助手逐题语义核查，非独立人工/盲审标注。
- 主要可观察问题：保留证据缺关键事实/关系
- 判读信心：high
- 备注：原始片段有两片导演身份，但未补双方生日；后续查询引入无关Priyadarshan，并从包中丢掉Heaven Soldiers一侧。A. Kodandarami Reddy被按句拆开，最终用错导演信息。
- 可并存标记：sufficiency_gap, moderator_regression, entity_mismatch, abbreviation_fragment, duplicate_slots

## 问题与标注

问题：Which film has the director born first, Priyaragalu or Heaven'S Soldiers?

参考答案（仅离线评分/审阅）：["Priyaragalu"]

| 方法 | 最终答案 | EM | F1 | 检索次数 | 总token |
|---|---|---|---|---|---|
| Original | Priyaragalu | 1.0 | 1.000000 | 3 | 30278 |
| A | Heaven'S Soldiers | 0.0 | 0.000000 | 4 | 15249 |
| B | We cannot determine which film has the director born first, Priyaragalu or Heaven'S Soldiers, based on the given information | 0.0 | 0.111111 | 4 | 14014 |
| C900 | Priyaragalu | 1.0 | 1.000000 | 4 | 14493 |
| D | Heaven'S Soldiers | 0.0 | 0.000000 | 2 | 10632 |

## D裁判逐轮输出

| 轮次（0起） | 提取后的答案 | EM | F1 |
|---|---|---|---|
| 0 | Om Sai Prakash | 0.0 | 0.000000 |
| 1 | Priyaragalu | 1.0 | 1.000000 |
| 2 | Heaven'S Soldiers | 0.0 | 0.000000 |

## D实际保留证据

状态：sufficient

- E1，Priyaragalu，corpus_index=15495381，sentence_id=1：Kodandarami Reddy.
- E2，Priyadarshan，corpus_index=12892234，sentence_id=0：Priyadarshan Priyadarshan (born Priyadarshan Soman Nair; 30 January 1957) is an Indian film director, producer, and screenwriter.
- E3，Priyadarshan，corpus_index=12892234，sentence_id=1：In a career spanning over three decades, he has directed more than 95 films in various Indian languages, predominantly in Malayalam and Hindi, while also having done six films in Tamil and two in Telugu.
- E4，Priyadarshan，corpus_index=12892234，sentence_id=2：Priyadarshan began his career in Malayalam cinema in the early 1980s and was active throughout the 1980s and 1990s.
- E5，Priyadarshan，corpus_index=12892234，sentence_id=3：Towards 2000s, he moved to Bollywood (Hindi cinema) and was active throughout the decade.
- E6，Priyadarshan，corpus_index=12892234，sentence_id=4：He has done about 26 films in Hindi alone, the highest number of films done
- E7，Priyaragalu，corpus_index=15495384，sentence_id=7：Priyaragalu Priyaragalu is 1997 Telugu romantic musical drama film, produced by Sunkara Madhu Murali under the Melody Theaters banner and directed by A.
- E8，Priyaragalu，corpus_index=15495384，sentence_id=8：Kodandarami Reddy.

## D实际取回的前三篇原文（按各次查询累积列出）

### 原文1，corpus_index=15495381

Priyaragalu
Priyaragalu Priyaragalu is 1997 Telugu romantic musical drama film, produced by Sunkara Madhu Murali under the Melody Theaters banner and directed by A. Kodandarami Reddy. It stars Jagapati Babu, Soundarya, Maheswari and Master Anand Vardhan in the lead roles, with music composed by M. M. Keeravani. The film was recorded as a ""Super Hit"" at the box office. The film was a remake of the Malayalam film ""Pappayude Swantham Appoos"". Madhu (Jagapathi Babu) is a topmost model who had resorted to his work after being unable to cope up with his wife Priya's (Soundarya) death. During the process, he unintentionally

### 原文2，corpus_index=17968570

"Heaven's Soldiers"
Heaven's Soldiers Heaven's Soldiers () is a 2005 South Korean period action-comedy film directed by Min Joon-ki. It combines elements of several genres such as war films, time travel and historical drama. The film begins with high-level military leaders from both North and South Korea discussing the surrender of a North Korean 50 Mt nuclear warhead () in a secret underground development bunker near the DMZ. The warhead was secretly jointly-designed, but international pressure has forced North and South Korea to hand over the device and close the facility. North Korean officer Major Kang Min-gil (Kim Seung-woo), displeased with the

### 原文3，corpus_index=5121335

"Heaven's Soldiers"
by his side as his staff officers. Financed with a comfortable budget by South Korean standards (), the film was a relative commercial success in 2005. Its theme - where North and South Koreans are forced into alliance under the leadership of a hero venerated in both parts of contemporary Korea - is clearly intended as a plea for Korean reunification. Heaven's Soldiers Heaven's Soldiers () is a 2005 South Korean period action-comedy film directed by Min Joon-ki. It combines elements of several genres such as war films, time travel and historical drama. The film begins with high-level military leaders

### 原文4，corpus_index=15495381

Priyaragalu
Priyaragalu Priyaragalu is 1997 Telugu romantic musical drama film, produced by Sunkara Madhu Murali under the Melody Theaters banner and directed by A. Kodandarami Reddy. It stars Jagapati Babu, Soundarya, Maheswari and Master Anand Vardhan in the lead roles, with music composed by M. M. Keeravani. The film was recorded as a ""Super Hit"" at the box office. The film was a remake of the Malayalam film ""Pappayude Swantham Appoos"". Madhu (Jagapathi Babu) is a topmost model who had resorted to his work after being unable to cope up with his wife Priya's (Soundarya) death. During the process, he unintentionally

### 原文5，corpus_index=15495384

Priyaragalu
a temple, where Kush Lav witnesses his mother Priya's soul under the illusion as leading to his survival. Finally, the movie ends with the marriage of Madhu & Sneha. The music was composed by M. M. Keeravani. All the songs are chartbusters. The music was released on T-Series Music Company. Priyaragalu Priyaragalu is 1997 Telugu romantic musical drama film, produced by Sunkara Madhu Murali under the Melody Theaters banner and directed by A. Kodandarami Reddy. It stars Jagapati Babu, Soundarya, Maheswari and Master Anand Vardhan in the lead roles, with music composed by M. M. Keeravani. The film was recorded

### 原文6，corpus_index=12892234

Priyadarshan
Priyadarshan Priyadarshan (born Priyadarshan Soman Nair; 30 January 1957) is an Indian film director, producer, and screenwriter. In a career spanning over three decades, he has directed more than 95 films in various Indian languages, predominantly in Malayalam and Hindi, while also having done six films in Tamil and two in Telugu. Priyadarshan began his career in Malayalam cinema in the early 1980s and was active throughout the 1980s and 1990s. Towards 2000s, he moved to Bollywood (Hindi cinema) and was active throughout the decade. He has done about 26 films in Hindi alone, the highest number of films done

## 离线数据集事实/支持标注

以下是原数据集提供的辅助标注，没有进入任何新在线查询或生成；这些标注本身也可能不完整，不能替代逐句判断。

- {"title": "Priyaragalu", "sentence_index": 0, "annotation_text": "Priyaragalu is 1997 Telugu romantic musical drama film, produced by Sunkara Madhu Murali under the Melody Theaters banner and directed by A. Kodandarami Reddy."}
- {"title": "Heaven's Soldiers", "sentence_index": 0, "annotation_text": "Heaven's Soldiers  is a 2005 South Korean period action-comedy film directed by Min Joon-ki."}
- {"title": "A. Kodandarami Reddy", "sentence_index": 0, "annotation_text": "Kodandarami Reddy (born July 1, 1950) is an Indian film director best known for his works in Telugu cinema."}
- {"title": "Min Joon-ki", "sentence_index": 0, "annotation_text": "Min Joon-ki (born February 19, 1968) is a South Korean film director."}

## D候选池与Original支持片段

候选片段可能仅有答案词/同名标题，不能据词面出现认定关系完整。

### D Top20

- Priyaragalu：Priyaragalu
Priyaragalu Priyaragalu is 1997 Telugu romantic musical drama film, produced by Sunkara Madhu Murali under the Melody Theaters banner and directed by A. Kodandarami Reddy. It stars Jagapati Babu, Soundarya, Maheswari and Master Anand Vardhan in the lead roles, with music composed by M. M. Keeravani. The film was recorded as a ""Super Hit"" at the box office. The film was a remake of the Malayalam film ""Pappayude Swantham Appoos"". Madhu (Jagapathi Babu) is a topmost model who had resorted to his work after being unable to cope up with his wife Priya's (Soundarya) death. During the process, he unintentionally
- Heaven's Soldiers："Heaven's Soldiers"
Heaven's Soldiers Heaven's Soldiers () is a 2005 South Korean period action-comedy film directed by Min Joon-ki. It combines elements of several genres such as war films, time travel and historical drama. The film begins with high-level military leaders from both North and South Korea discussing the surrender of a North Korean 50 Mt nuclear warhead () in a secret underground development bunker near the DMZ. The warhead was secretly jointly-designed, but international pressure has forced North and South Korea to hand over the device and close the facility. North Korean officer Major Kang Min-gil (Kim Seung-woo), displeased with the
### Original实际证据

- Priyaragalu：Priyaragalu
Priyaragalu Priyaragalu is 1997 Telugu romantic musical drama film, produced by Sunkara Madhu Murali under the Melody Theaters banner and directed by A. Kodandarami Reddy. It stars Jagapati Babu, Soundarya, Maheswari and Master Anand Vardhan in the lead roles, with music composed by M. M. Keeravani. The film was recorded as a ""Super Hit"" at the box office. The film was a remake of the Malayalam film ""Pappayude Swantham Appoos"". Madhu (Jagapathi Babu) is a topmost model who had resorted to his work after being unable to cope up with his wife Priya's (Soundarya) death. During the process, he unintentionally
- A. Kodandarami Reddy："A. Kodandarami Reddy"
A. Kodandarami Reddy Kodandarami Reddy (born July 1, 1950) is an Indian film director best known for his works in Telugu cinema. His association with Chiranjeevi created blockbusters in multiple genres such as ""Nyayam Kavali"" (1981), ""Khaidi"" (1983), ""Abhilasha"" (1983), ""Goonda"" (1984), ""Challenge"" (1984), ""Donga"" (1985), ""Rakshasudu"" (1986), ""Pasivadi Pranam"" (1987), ""Athaku Yamudu Ammayiki Mogudu"" (1989), ""Kondaveeti Donga"", (1990), and ""Muta Mestri"" (1993). In 2013 he received the ""Bommireddy Narasimha Reddy National Award"" for Life Time Achievement. etc. Reddy married to Bharathi. His first son Sunil, a business man. He directed the 2007 film ""Godava"" under his home production to
- Heaven's Soldiers："Heaven's Soldiers"
Heaven's Soldiers Heaven's Soldiers () is a 2005 South Korean period action-comedy film directed by Min Joon-ki. It combines elements of several genres such as war films, time travel and historical drama. The film begins with high-level military leaders from both North and South Korea discussing the surrender of a North Korean 50 Mt nuclear warhead () in a secret underground development bunker near the DMZ. The warhead was secretly jointly-designed, but international pressure has forced North and South Korea to hand over the device and close the facility. North Korean officer Major Kang Min-gil (Kim Seung-woo), displeased with the

## 输入记录及SHA256

- Original：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Original_DRAG/2wiki_dev_2683.json`；SHA256 `df866c092fb74870e4c1a55a942ed647ddff5630ca09eae2229f84663a30477f`。
- C900：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_C900/2wiki_dev_2683.json`；SHA256 `8ae64b872650c17d8ca3d3540007f4309ee75f37618c4869a898b4a367b1e849`。
- D：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_D900/2wiki_dev_2683.json`；SHA256 `043f3537dafdc62c55684491d5f9dc56ed65f085d1da82e023d8cad0696bd6ab`。
