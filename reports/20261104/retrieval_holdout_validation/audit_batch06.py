from save_audit_batch import save
rows=[]
for pkg,quote in [('pkg_323ac3290aa7f5','Cash\'s films included ""Klute"" (1971)'),('pkg_abf0b1ac60e232','Cash\'s films included ""Klute"" (1971)'),('pkg_8cdbce5173845c','""Uptown Saturday Night"" (1974)'),('pkg_eab9e1468f0353','""Uptown Saturday Night"" (1974)')]:
 rows.append((pkg,'full','unsupported',[quote,'Sister, Sister is a 1982 American drama television movie'],'相应1971/1974电影都在RosalindCash片目且早于1982，按题面未限定唯一前作，预测可由原句和年份比较支持。gold TheOmegaMan未在包内；不能因未命中该单一标签否认这些有据替代答案。',False))
for pkg,quote in [('pkg_124c20eeaf17a0','The third largest is Manchester Airport, in Manchester'),('pkg_50af953b9e9740','The third largest is Manchester Airport, in Manchester'),('pkg_3a67ecc0628e12',"London's second-busiest airport, London-Gatwick"),('pkg_4791097e71a147',"London's second-busiest airport, London-Gatwick")]:
 rows.append((pkg,'label_ambiguous','label_ambiguous',quote,'Manchester为第三大、Gatwick为第二大；但outsideLondon指城市行政范围还是伦敦服务机场群不清。长包把Gatwick列伦敦枢纽，短包缺Gatwick实际所在地；Manchester与gold Gatwick之争不能在当前包内无条件裁决。',False))
rows.append(('pkg_6e6a40011b269e','full','full',['screenwriter blacklisted by the Hollywood film studios','won him and Michael Kanin an Academy Award for Writing Original Screenplay in 1942.'],'黑名单身份、共同获奖者及1942年份都明确，完整支持。',False))
for pkg,quote in [('pkg_7f6ad6a9bece24','in 1942 for writing the Katharine Hepburn-Spencer Tracy film comedy'),('pkg_c7fbee1cc34ba1','in 1942 for writing the Katharine Hepburn-Spencer Tracy film comedy'),('pkg_ca649ab7290e78','shared an Academy Award with Ring Lardner Jr. in 1942')]:
 rows.append((pkg,'full','full',quote,'MichaelKanin共同奥斯卡获奖年份直接给1942，足以定位所问年份。没有把旁边Blankfort/AlbertMaltz的黑名单关系移植为Lardner身份证明，附加身份边仍未独立核实。',False))
save(rows)
