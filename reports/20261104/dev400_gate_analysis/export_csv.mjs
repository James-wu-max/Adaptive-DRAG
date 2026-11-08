import fs from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {createHash} from 'node:crypto';
import {Workbook} from '@oai/artifact-tool';

const inputPath=process.argv[2];
const outputDir=process.argv[3];
if(!inputPath||!outputDir)throw new Error('Expected matrix JSON and output directory');
const payload=JSON.parse(await fs.readFile(inputPath,'utf8'));
const workbook=Workbook.create();
const expected={paired_results:400,gate_divergence:400,gate_audit:30};
const sheets={};
for(const [name,table] of Object.entries(payload)){
  if(table.rows.length!==expected[name])throw new Error(`Wrong row count for ${name}`);
  const matrix=[table.headers,...table.rows];
  if(matrix.some(row=>row.length!==table.headers.length))throw new Error('Nonrectangular CSV');
  if(matrix.some(row=>row.some(value=>typeof value==='string'&&value.startsWith('='))))throw new Error('Literal equals value requires explicit handling');
  const sheet=workbook.worksheets.add(name);
  sheet.getRangeByIndexes(0,0,matrix.length,table.headers.length).values=matrix;
  sheet.showGridLines=false;
  sheet.getRange('A1:C6').format.font={name:'Arial',size:10};
  sheet.getRange('A1:C1').format.fill='#243746';
  sheet.getRange('A1:C1').format.font={name:'Arial',size:10,bold:true,color:'#FFFFFF'};
  sheet.getRange('A1:A6').format.columnWidthPx=150;
  sheet.getRange('B1:B6').format.columnWidthPx=140;
  sheet.getRange('C1:C6').format.columnWidthPx=690;
  sheet.getRange('A1:C6').format.wrapText=true;
  sheet.getRange('A1:C1').format.rowHeightPx=36;
  sheet.getRange('A2:C6').format.rowHeightPx=88;
  sheets[name]={sheet,matrix};
}
workbook.recalculate();
const qa={output_format:'CSV only; no workbook delivered',encoding:'UTF-8 BOM',dialect:'RFC4180, CRLF, quoted nonempty fields',csv_export:'Artifact Tool authored/read-back values serialized with RFC4180; no undocumented CSV-export API',files:{}};
const previewDir=path.join(path.dirname(fileURLToPath(import.meta.url)),'previews');
await fs.mkdir(previewDir,{recursive:true});
await fs.mkdir(outputDir,{recursive:true});
for(const [name,{sheet,matrix}] of Object.entries(sheets)){
  const values=sheet.getRangeByIndexes(0,0,matrix.length,matrix[0].length).values;
  if(values.length!==matrix.length)throw new Error('Read-back row count mismatch');
  for(let r=0;r<matrix.length;r++)for(let c=0;c<matrix[0].length;c++){
    const expectedValue=matrix[r][c]??null;
    const actualValue=values[r][c]??null;
    if(actualValue!==expectedValue)throw new Error(`Artifact read-back mismatch ${name} ${r},${c}`);
  }
  const quote=value=>value==null?'':`"${String(value).replaceAll('"','""')}"`;
  const csv='\uFEFF'+values.map(row=>row.map(quote).join(',')).join('\r\n')+'\r\n';
  const target=path.join(outputDir,name+'.csv');
  await fs.writeFile(target,csv,'utf8');
  const inspect=await workbook.inspect({kind:'region',sheetId:name,range:'A1:C3',maxChars:700,tableMaxRows:3,tableMaxCols:3,tableMaxCellChars:100});
  console.log(inspect.ndjson);
  const preview=await workbook.render({sheetName:name,range:'A1:C6',scale:1,format:'png'});
  await fs.writeFile(path.join(previewDir,name+'.png'),new Uint8Array(await preview.arrayBuffer()));
  qa.files[name+'.csv']={rows:matrix.length-1,columns:matrix[0].length,all_cells_exact_readback:true,sha256:createHash('sha256').update(await fs.readFile(target)).digest('hex')};
}
const errors=await workbook.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!|#NULL!|#SPILL!|#CALC!',options:{useRegex:true,maxResults:20},summary:'Final CSV authoring error scan',maxChars:1200});
qa.formula_error_scan=errors.ndjson;
await fs.writeFile(path.join(outputDir,'csv_authoring_qa.json'),JSON.stringify(qa,null,2)+'\n');
console.log(JSON.stringify(qa));
