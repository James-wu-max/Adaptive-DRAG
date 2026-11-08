from save_audit_batch import save
rows=[]
for pkg in ['pkg_23d0e7c3a0cbdb','pkg_477b5187da0521','pkg_605923391a1ad3','pkg_92a0d1d49a288d']:
 rows.append((pkg,'full','full','clockwise circulation in the southern hemisphere','南半球低压旋转方向及inward直接在同一句给出，支持预测与参考中Clockwise这个正确值。参考集合同时含Counterclockwise等反向“别名”是标签噪声，不表示那些反向值也受证据支持；原评分不改。',False))
for pkg in ['pkg_0f6814e0f27489','pkg_40f50e7241e338','pkg_9e584e797eae7a','pkg_c83aae4fc473b3']:
 rows.append((pkg,'partial','full',['mostly in the Lake District and the Norfolk Broads','Windermere and Coniston Water'],'LakeDistrict与虚构湖泊由Windermere/Coniston构成有据，支持参考核心地区；预测另写north-westEngland，包内没有该地理方位原句。只将整个带方位预测判部分，未否认核心地区有支持。',False))
for pkg in ['pkg_30cedf5ae606a5','pkg_ca59a6d97c5e2a']:
 rows.append((pkg,'partial','full','one of a category of medical tools which enter the skin','词源under+skin和器械进入皮肤支持参考penetrateunder；但压缩包未保留inject substances功能句，预测附带注入物质的实质功能未完整获证。',False))
for pkg in ['pkg_91c7b5260718c1','pkg_a7994995509480']:
 rows.append((pkg,'full','full',['one of a category of medical tools which enter the skin','to inject substances into the body'],'词源、穿入皮肤和注射功能同时明确；含withdraw的版本也有extractfluids原句，支持完整预测及参考。',False))
save(rows)
