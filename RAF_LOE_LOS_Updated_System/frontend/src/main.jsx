import React, {useState} from 'react';
import {createRoot} from 'react-dom/client';
import {Upload, FileText, Brain, Calculator, Users, Download} from 'lucide-react';
import './style.css';

const API = import.meta.env.VITE_API_URL || 'http://localhost:8000';
function App(){
  const [caseId,setCaseId]=useState(''); const [calcId,setCalcId]=useState(''); const [out,setOut]=useState('');
  const [caseForm,setCaseForm]=useState({reference:'RAF-001', claimant_name:'Claimant Name', matter_type:'LOE', attorney:'Attorney'});
  const [loe,setLoe]=useState({case_id:0, pre_morbid_annual_income:250000, post_morbid_annual_income:120000, past_years:2, future_years:25, annual_escalation:0.06, discount_rate:0.045, past_contingency:0.05, future_contingency:0.15, retirement_age:65});
  const [los,setLos]=useState({case_id:0, deceased_annual_income:300000, spouse_income:0, past_years:1, future_escalation:0.06, discount_rate:0.045, contingency:0.10, beneficiaries:[{name:'Spouse', relationship:'Spouse', support_share:0.4, dependency_years:20},{name:'Child', relationship:'Child', support_share:0.2, dependency_years:10}]});
  const [file,setFile]=useState(null); const [excel,setExcel]=useState(null);
  const show=(x)=>setOut(typeof x==='string'?x:JSON.stringify(x,null,2));
  async function createCase(){const r=await fetch(API+'/cases',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(caseForm)}); const j=await r.json(); setCaseId(j.id); setLoe({...loe,case_id:j.id}); setLos({...los,case_id:j.id}); show(j)}
  async function uploadIP(){const fd=new FormData(); fd.append('file',file); const r=await fetch(`${API}/documents/upload/${caseId}?document_type=IP Report`,{method:'POST',body:fd}); show(await r.json())}
  async function uploadExcel(){const fd=new FormData(); fd.append('file',excel); const r=await fetch(`${API}/learning/upload-loe-excel`,{method:'POST',body:fd}); show(await r.json())}
  async function runLOE(){const r=await fetch(API+'/calculate/loe',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({...loe,case_id:Number(caseId)})}); const j=await r.json(); setCalcId(j.calculation_id); show(j)}
  async function runLOS(){const r=await fetch(API+'/calculate/los',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({...los,case_id:Number(caseId)})}); const j=await r.json(); setCalcId(j.calculation_id); show(j)}
  async function report(type){const r=await fetch(API+'/reports/generate',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({case_id:Number(caseId),calculation_id:Number(calcId),report_type:type})}); const j=await r.json(); show({...j, word_url: API+j.word_download, pdf_url: API+j.pdf_download})}
  const input=(obj,set,k,type='text')=><input type={type} value={obj[k]} onChange={e=>set({...obj,[k]: type==='number'?Number(e.target.value):e.target.value})}/>;
  return <div><header><h1>RAF LOE & LOS System</h1><p>IP Report Reader • AI Learning • Earnings Descriptions • LOE/LOS Calculations • Word/PDF Actuarial Reports</p></header><main>
    <section className="card"><h2><FileText/> Case Setup</h2><div className="grid">{input(caseForm,setCaseForm,'reference')}{input(caseForm,setCaseForm,'claimant_name')}{input(caseForm,setCaseForm,'attorney')}<select value={caseForm.matter_type} onChange={e=>setCaseForm({...caseForm,matter_type:e.target.value})}><option>LOE</option><option>LOS</option><option>LOE & LOS</option></select></div><button onClick={createCase}>Create Case</button><p>Active Case ID: <b>{caseId}</b> | Active Calculation ID: <b>{calcId}</b></p></section>
    <section className="card"><h2><Upload/> IP Report Upload & Extraction</h2><input type="file" onChange={e=>setFile(e.target.files[0])}/><button onClick={uploadIP} disabled={!caseId||!file}>Read IP Report & Generate Extraction</button></section>
    <section className="card"><h2><Brain/> AI Learning from Previous LOE Excel Models</h2><input type="file" accept=".xlsx,.xlsm,.xls" onChange={e=>setExcel(e.target.files[0])}/><button onClick={uploadExcel} disabled={!excel}>Upload Previous LOE Excel Model for Learning</button><p>The backend stores formula patterns, sheet names, assumptions, tax/cap/CPI/contingency mentions and uses them as a learning base.</p></section>
    <section className="card"><h2><Calculator/> Loss of Earnings Calculation Window</h2><div className="grid">{['pre_morbid_annual_income','post_morbid_annual_income','past_years','future_years','annual_escalation','discount_rate','past_contingency','future_contingency','retirement_age'].map(k=><label key={k}>{k.replaceAll('_',' ')}{input(loe,setLoe,k,'number')}</label>)}</div><button onClick={runLOE} disabled={!caseId}>Calculate LOE</button></section>
    <section className="card"><h2><Users/> Loss of Support Calculation Window</h2><div className="grid">{['deceased_annual_income','spouse_income','past_years','future_escalation','discount_rate','contingency'].map(k=><label key={k}>{k.replaceAll('_',' ')}{input(los,setLos,k,'number')}</label>)}</div><textarea rows="6" value={JSON.stringify(los.beneficiaries,null,2)} onChange={e=>{try{setLos({...los,beneficiaries:JSON.parse(e.target.value)})}catch{}}}/><button onClick={runLOS} disabled={!caseId}>Calculate LOS</button></section>
    <section className="card"><h2><Download/> Generate Actuarial Reports</h2><button onClick={()=>report('LOE')} disabled={!calcId}>Generate LOE Word + PDF</button><button onClick={()=>report('LOS')} disabled={!calcId}>Generate LOS Word + PDF</button></section>
    <section className="card"><h2>System Output</h2><pre>{out}</pre></section>
  </main></div>
}
createRoot(document.getElementById('root')).render(<App/>);
