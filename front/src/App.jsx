import {useEffect,useRef,useState} from 'react';
import WorkflowLayout from './components/WorkflowLayout';
import UploadPage from './pages/UploadPage';
import StagePage from './pages/StagePage';
import {TASKS,DEFAULT_WORKFLOW} from './services/workflowDefinition';
import {executeTask1,executeTask,reviewTask,getReviewState,rerunTask} from './services/workflowApi';
const done = r => ['approved','completed'].includes(r?.status);
export default function App(){
 const [results,setResults]=useState({}), [view,setView]=useState(0), [busy,setBusy]=useState(false), [error,setError]=useState('');
 const locked=useRef(false);
 const reached=TASKS.reduce((n,t)=>results[t.id] ? Math.max(n,Math.min(9,t.stage+(done(results[t.id])?1:0))) : n,0);
 useEffect(()=>{
  const session=sessionStorage.getItem('hitl-session'); if(!session)return;
  let active=true; locked.current=true;
  async function restore(){
   setBusy(true);
   try {
    const saved={}; let page=0;
    for(const task of TASKS){
     // Stop at the first unexecuted task; do not hide server/network failures.
     let response;
     try {response=await getReviewState(session,task);}
     catch(e){if(e.status===409)break; throw e;}
     saved[task.id]=response; page=Math.min(9,task.stage+(done(response)?1:0));
     if(!done(response))break;
    }
    if(active){setResults(saved);setView(page);}
   }catch(e){if(active)setError(e.message);}
   finally{if(active){locked.current=false;setBusy(false);}}
  }
  restore(); return ()=>{active=false;};
 },[]);
 async function perform(action){
  if(locked.current)return; locked.current=true;setBusy(true);setError('');
  try{await action();}catch(e){setError(e.message);throw e;}finally{locked.current=false;setBusy(false);}
 }
 function save(task,response,invalidate=true){
  setResults(old=>Object.fromEntries([...Object.entries(old).filter(([id])=>!invalidate || TASKS.find(t=>t.id===id).stage<task.stage),[task.id,response]]));
 }
 async function upload(a,b){
  try {await perform(async()=>{const response=await executeTask1(a,b);sessionStorage.setItem('hitl-session',response.session_id);setResults({task1:response});setView(1);});}catch{/* shown above */}
 }
 const task=TASKS[view-1], result=task&&results[task.id], previous=TASKS[view-2];
 const ready=view===1 || done(results[previous?.id]);
 async function run(){try{await perform(async()=>save(task,result ? await rerunTask(task,result) : await executeTask(task,results[previous.id])));}catch{/* shown above */}}
 async function review(feedback,action){await perform(async()=>{const response=await reviewTask(task,result,feedback,action);save(task,response,action!=='approve');if(action==='approve')setView(Math.min(9,view+1));});}
 return <WorkflowLayout stage={view} executionStage={reached} status={busy?'running':error?'error':'idle'} workflow={DEFAULT_WORKFLOW} onNavigate={n=>{if(!busy && n<=reached){setView(n);setError('');}}}>
  {error&&<div role="alert" className="alert alert-error">{error}</div>}
  {view===0?<UploadPage hasResult={Boolean(results.task1)} busy={busy} onRunTask1={upload}/>:<StagePage key={task.id} task={task} result={result} ready={ready} busy={busy} onRun={run} onReview={review} onNext={()=>setView(Math.min(9,view+1))} onBack={()=>setView(view-1)}/>}
 </WorkflowLayout>;
}
