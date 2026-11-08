import fs from 'node:fs/promises';
import path from 'node:path';
import {createHash} from 'node:crypto';
import {Workbook} from '@oai/artifact-tool';

const [input,outputDir]=process.argv.slice(2);
if(!input||!outputDir)throw new Error('Expected JSON matrix and output directory');
const payload=JSON.parse(await fs.readFile(input,'utf8'));
const expected={gate_audit_human_reviewed:30,nogate_vs_norelation:400,norelation_pair_checks:400,norelation_ai_review:56,gate_audit_ai_reviewed:30};
const book=Workbook.create();
for(const [name,t] of Object.entries(payload)){
  if(t.rows.length!==expected[name])throw new Error('Unexpected export size');
  const matrix=[t.headers,...t.rows];
  if(matrix.some(row=>row.length!==t.headers.length))throw new Error('Nonrectangular table');
  if(matrix.some(row=>row.some(v=>typeof v==='string'&&v.startsWith('='))))throw new Error('Literal equals value needs explicit handling');
  const s=book.worksheets.add(name);
  s.getRangeByIndexes(0,0,matrix.length,t.headers.length).values=matrix;
  s.showGridLines=false;s.getRange('A1:C6').format.font={name:'Arial',size:10};
  s.getRange('A1:C1').format.fill='#243746';s.getRange('A1:C1').format.font={name:'Arial',size:10,bold:true,color:'#FFFFFF'};
  s.getRange('A1:A6').format.columnWidthPx=150;s.getRange('B1:B6').format.columnWidthPx=140;s.getRange('C1:C6').format.columnWidthPx=690;
  s.getRange('A1:C6').format.wrapText=true;s.getRange('A1:C1').format.rowHeightPx=36;s.getRange('A2:C6').format.rowHeightPx=88;
  book.recalculate();
  const read=s.getRangeByIndexes(0,0,matrix.length,t.headers.length).values;
  for(let r=0;r<matrix.length;r++)for(let c=0;c<t.headers.length;c++)if((read[r][c]??null)!==(matrix[r][c]??null))throw new Error(JSON.stringify({problem:'Read-back mismatch',name,row:r,column:c,header:t.headers[c],expected:String(matrix[r][c]).slice(0,120),actual:String(read[r][c]).slice(0,120)}));
  const quote=v=>v==null?'':`"${String(v).replaceAll('"','""')}"`;
  const content='\uFEFF'+read.map(row=>row.map(quote).join(',')).join('\r\n')+'\r\n';
  await fs.mkdir(outputDir,{recursive:true});const target=path.join(outputDir,name+'.csv');
  try{const previous=await fs.readFile(target,'utf8');if(previous!==content)throw new Error('Refusing to overwrite changed CSV; preserve human edits and export only the other table.');}
  catch(error){if(error.code!=='ENOENT')throw error;await fs.writeFile(target,content,'utf8');}
  const inspect=await book.inspect({kind:'region',sheetId:name,range:'A1:C3',maxChars:600,tableMaxRows:3,tableMaxCols:3,tableMaxCellChars:80});console.log(inspect.ndjson);
  const preview=await book.render({sheetName:name,range:'A1:C6',scale:1,format:'png'});const previewDir=path.join(outputDir,'authoring_previews');await fs.mkdir(previewDir,{recursive:true});await fs.writeFile(path.join(previewDir,name+'.png'),new Uint8Array(await preview.arrayBuffer()));
  const qa={rows:t.rows.length,columns:t.headers.length,all_cells_exact_readback:true,encoding:'UTF-8 BOM',sha256:createHash('sha256').update(await fs.readFile(target)).digest('hex')};
  await fs.writeFile(path.join(outputDir,name+'_authoring_qa.json'),JSON.stringify(qa,null,2)+'\n');console.log(JSON.stringify({name,...qa}));
}
