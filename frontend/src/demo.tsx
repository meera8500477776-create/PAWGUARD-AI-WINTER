import React from 'react';
import {Link} from 'react-router-dom';
import {Context,api} from './account';
type Readiness = {checked_at:string;features:Record<string,{status:string;detail:string}>;fixtures:Record<string,number>};
const stepChecks=['authentication','animal_reports','animal_detection','weather','rescue_routes','volunteer_tracking','shelters','missing_matching','adoption','campaigns','analytics'];
const recommendedInputs:Record<string,string>={report:'Use your own permitted JPEG/PNG/WebP animal photo (up to 8 MB). The application never manufactures one.',scanner:'Select a real uploaded report. YOLO, classifier, pose and segmentation require local model weights; an unavailable result is reported as such.',exposure:'Default: Hyderabad. The weather button makes an external Open-Meteo request; never present stored values as live.',command:'Select a saved fictional report and a demo shelter, review the plan, approve it, then optionally request an OSRM road preview.',volunteer:'Role must be assigned by an administrator. Tracking positions are simulated coordinates.',shelters:'Public organizations are sourced directory entries; demo shelter occupancy is not actual capacity.',missing:'Create a report with a permitted image before registering a missing animal; coordinator reviews similarity results.',adoption:'Administrator can seed 5 fictional animals using Prepare demo records.',donations:'Administrator can seed 6 fictional campaigns. A pledge is a simulation and processes no payment.',ml:'Coordinator/administrator can view actual database aggregates and local metric artifacts.'};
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
 const [readiness,setReadiness]=React.useState<Readiness|null>(null);
 const [readinessError,setReadinessError]=React.useState('');
 const [checking,setChecking]=React.useState(false);
 const check=React.useCallback(async()=>{if(!user)return;setChecking(true);setReadinessError('');try{setReadiness(await api<Readiness>('/demo/readiness'))}catch(e){setReadinessError(e instanceof Error?e.message:String(e))}finally{setChecking(false)}},[user]);
 React.useEffect(()=>{setReadiness(null);if(user)void check()},[user,check]);
 return <main id="main-content" className="section"><span className="eyebrow">REVIEWER EXPERIENCE</span><h1>Explore PAWGUARD AI</h1><p>Guided demonstration · fictional community records · no actual dispatch, adoption or payments.</p><p>Current role: {user?.role??'Signed out'} · {done.length} / {steps.length} steps reviewed by you.</p><p>Feature readiness is derived from the running backend; it does not claim tests have passed or that an AI model has made a prediction.</p>{user&&<button className="plain-button" disabled={checking} onClick={()=>void check()}>{checking?'Checking…':'Refresh live readiness'}</button>}{readinessError&&<p role="alert">{readinessError}</p>}{readiness&&<p role="status">Backend checked: {readiness.checked_at} · Fictional shelters: {readiness.fixtures.fictional_shelters} · fictional animals: {readiness.fixtures.fictional_adoption_listings} · fictional campaigns: {readiness.fixtures.fictional_campaigns}</p>}
 {user?.role==='administrator'&&<button className="primary" disabled={busy} onClick={async()=>{setBusy(true);try{await api('/demo/seed',{method:'POST'});setMessage('Demo community records ready.');await check()}catch(e){setMessage(e instanceof Error?e.message:String(e))}finally{setBusy(false)}}}>{busy?'Preparing…':'Prepare demo records'}</button>}
 {message&&<p role="status">{message}</p>}
 <div className="shelter-grid">{steps.map(([path,title,description,role],i)=><article className="shelter-card" key={path}><small>STEP {i+1} · {role}</small>{readiness?.features[stepChecks[i]]&&<p><strong>Runtime status: {readiness.features[stepChecks[i]].status.replaceAll('_',' ')}</strong><small> {readiness.features[stepChecks[i]].detail}</small></p>}<h2>{title}</h2><p>{description}</p>{recommendedInputs[path]&&<p><small>Testing: {recommendedInputs[path]}</small></p>}<Link className="primary" to={'/'+path}>Open feature</Link><p><label><input type="checkbox" checked={done.includes(path)} onChange={e=>setDone(old=>e.target.checked?[...old,path]:old.filter(x=>x!==path))}/> Reviewed manually</label></p></article>)}</div><p>Demo review checklist is stored only for this page session; checked items are not certified tests. Use Account to switch authorized roles. A checked step is a presenter note, not an automated test result.</p></main>
}
