# 2wiki/dev_184

问题：Which film has the director born later, Jesse James' Women or Ride Lonesome?

核查来源：当前助手逐句审阅，非独立盲审；答案正误不作为关系是否覆盖的标签。

| 方法 | 核心关系状态 | 含全部描述限定的状态 | 模型判充分 | 最终答案（仅对照） |
|---|---|---|---|---|
| C900 | 缺少至少一个核心关系 | 缺少至少一个核心关系 | False | Jesse James' Women |
| D | 缺少至少一个核心关系 | 缺少至少一个核心关系 | True | Jesse James' Women |

## 必要关系逐项核对

| 关系 | 核心/附加 | C900实际原句 | D实际原句 | 解释 |
|---|---|---|---|---|
| R1 Jesse James Women→导演Don Red Barry | 核心 | 保留包未建立。 无可引用的保留句。 | 保留包未建立。 无可引用的保留句。 | Jesse James人物/其他电影不能替换。 |
| R2 Ride Lonesome→导演Budd Boetticher | 核心 | 原句明确支持。 E1 [Ride Lonesome] Ride Lonesome Ride Lonesome is a 1959 CinemaScope Western film directed by Budd Boetticher starring Randolph Scott, Karen Steele, Pernell Roberts, Lee Van Cleef, and James Coburn in his film debut. | 原句明确支持。 E1 [Ride Lonesome] Ride Lonesome Ride Lonesome is a 1959 CinemaScope Western film directed by Budd Boetticher starring Randolph Scott, Karen Steele, Pernell Roberts, Lee Van Cleef, and James Coburn in his film debut. | Ride(2014)不是Ride Lonesome。 |
| R3 Don Red Barry→1912出生 | 核心 | 保留包未建立。 无可引用的保留句。 | 保留包未建立。 无可引用的保留句。 | 电影上映年份不是导演出生日期。 |
| R4 Budd Boetticher→1916出生 | 核心 | 原句明确支持。 E2 [Budd Boetticher] ( ; July 29, 1916 – November 29, 2001) was an American film director. | 保留包未建立。 无可引用的保留句。 | C仅补到这一侧的导演日期。 |

## C900全部实际保留句

- E1；Ride Lonesome；corpus_index=17053901，sentence_id=0：Ride Lonesome Ride Lonesome is a 1959 CinemaScope Western film directed by Budd Boetticher starring Randolph Scott, Karen Steele, Pernell Roberts, Lee Van Cleef, and James Coburn in his film debut.
- E2；Budd Boetticher；corpus_index=7325507，sentence_id=1：( ; July 29, 1916 – November 29, 2001) was an American film director.
- E3；Budd Boetticher；corpus_index=8126125，sentence_id=8：(1867–1953) and Georgia Naas Boetticher (1888–1955)
- E4；Ride Lonesome；corpus_index=4488013，sentence_id=3：Ride Lonesome Ride Lonesome is a 1959 CinemaScope Western film directed by Budd Boetticher starring Randolph Scott, Karen Steele, Pernell Roberts, Lee Van Cleef, and James Coburn in his film debut.
- E5；The Assassination of Jesse James by the Coward Robert Ford；corpus_index=20801537，sentence_id=1：The release date was postponed to February 2007 at first, but ultimately set for a September 21, 2007 release, almost two years after filming was completed.
- E6；Jesse James (customizer)；corpus_index=18823473，sentence_id=0：wife, Karla James, to whom he was married from 1991 to 2002; and a daughter with his second wife, stripper/adult actress/producer Janine Lindemulder, to whom he was married from 2002 to 2004.
- E7；Jesse James (customizer)；corpus_index=18823473，sentence_id=1：On July 16, 2005, James married his third wife, actress Sandra Bullock.
- E8；Jesse James (customizer)；corpus_index=18823473，sentence_id=2：They met when she arranged for her 10-year-old godson, a fan, to tour the set of ""Monster Garage"".

原记录：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_C900/2wiki_dev_184.json`。

## D全部实际保留句

- E1；Ride Lonesome；corpus_index=17053901，sentence_id=0：Ride Lonesome Ride Lonesome is a 1959 CinemaScope Western film directed by Budd Boetticher starring Randolph Scott, Karen Steele, Pernell Roberts, Lee Van Cleef, and James Coburn in his film debut.
- E2；Ride Lonesome；corpus_index=4488013，sentence_id=3：Ride Lonesome Ride Lonesome is a 1959 CinemaScope Western film directed by Budd Boetticher starring Randolph Scott, Karen Steele, Pernell Roberts, Lee Van Cleef, and James Coburn in his film debut.
- E3；Ride (2014 film)；corpus_index=6788238，sentence_id=1：Ride (2014 film) Ride is a 2014 American drama film written and directed by Helen Hunt.
- E4；Ride (2014 film)；corpus_index=6788238，sentence_id=2：The film stars Helen Hunt, Luke Wilson, Brenton Thwaites and Leonor Varela.
- E5；Ride Lonesome；corpus_index=17053901，sentence_id=1：This Eastmancolor film is one of Boetticher's so-called ""Ranown cycle"" of westerns, made with Randolph Scott, executive producer Harry Joe Brown and screenwriter Burt Kennedy, beginning with ""Seven Men from Now"".
- E6；Ride (2014 film)；corpus_index=6788238，sentence_id=0：a director."" On Metacritic, the film has a score of 48 out of 100, based on 16 critics, indicating ""mixed or average reviews"".

原记录：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_D900/2wiki_dev_184.json`。

