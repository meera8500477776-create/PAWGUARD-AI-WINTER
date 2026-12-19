import React from 'react';
import {Link} from 'react-router-dom';
import {Context,api} from './account';
const steps=[
 ['account','Account','Register or sign in with your own credentials.','Any user'],
 ['report','Report an animal','Open Report animal, choose a permitted animal photograph, enter Hyderabad demo coordinates and submit.','Any signed-in user'],
 ['scanner','Vision studio','Select the report and run detection, classification, pose or segmentation. Model weights are required; show only actual results.','Report owner or authorized staff'],
 ['exposure','Winter intelligence','Get live weather, then view exposure screening and recommendations.','Any signed-in user'],
 ['command','Rescue command','Review reports, create and approve a proposal, assign an available volunteer, and inspect the map.','Administrator or coordinator'],
 ['volunteer','Volunteer workspace','Set availability, accept an assigned mission and advance its status.','Volunteer'],
 ['shelters','Shelter centre','Search Hyderabad coordinates, inspect capacity and record an eligible admission.','Any signed-in user; manager for admissions'],
 ['missing','Missing animals','Register your own report and request authorized visual matching.','Owner; coordinator for matching'],
 ['adoption','Adoption centre','Browse labelled demo animals, submit an application and review its status.','Any signed-in user'],
 ['donations','Giving centre','Choose a demo campaign, pledge a simulated amount and inspect contribution history.','Any signed-in user'],
 ['ml','AI lab','Inspect evaluation evidence, analytics and the Strands assistant if configured.','Authorized staff'],
];
export function DemoTour(){
 const {user}=React.useContext(Context);
 const [done,setDone]=React.useState<string[]>([]);
 const [message,setMessage]=React.useState('');
 const [busy,setBusy]=React.useState(false);
 return <main id="main-content" className="section"><span className="eyebrow">REVIEWER EXPERIENCE</span><h1>Explore PAWGUARD AI</h1><p>Guided demonstration · fictional community records · no actual dispatch, adoption or payments.</p><p>Current role: {user?.role??'Signed out'} · {done.length} / {steps.length} steps reviewed by you.</p>
 {user?.role==='administrator'&&<button className="primary" disabled={busy} onClick={async()=>{setBusy(true);try{await api('/demo/seed',{method:'POST'});setMessage('Demo community records ready.')}catch(e){setMessage(e instanceof Error?e.message:String(e))}finally{setBusy(false)}}}>{busy?'Preparing…':'Prepare demo records'}</button>}
 {message&&<p role="status">{message}</p>}
 <div className="shelter-grid">{steps.map(([path,title,description,role],i)=><article className="shelter-card" key={path}><small>STEP {i+1} · {role}</small><h2>{title}</h2><p>{description}</p><Link className="primary" to={'/'+path}>Open feature</Link><p><label><input type="checkbox" checked={done.includes(path)} onChange={e=>setDone(old=>e.target.checked?[...old,path]:old.filter(x=>x!==path))}/> Reviewed manually</label></p></article>)}</div><p>Use Account to switch authorized roles. A checked step is a presenter note, not an automated test result.</p></main>
}
