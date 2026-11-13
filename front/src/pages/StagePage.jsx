import ResultViewer from '../components/ResultViewer';
import FeedbackPanel from '../components/FeedbackPanel';
import {useState} from 'react';
export default function StagePage({task,result,ready,busy,onRun,onReview,onNext,onBack}) {
 const [tab,setTab]=useState(0);
 const outputs=result?.result?.task_outputs || [];
 const showTabs=task.id==='task3' && outputs.length>1;
 const complete = ['completed','approved'].includes(result?.status);
 return <section>
  <span className="eyebrow">Stage {task.group}</span><h1>{task.name}</h1>
  <button className="button button-secondary" disabled={busy} onClick={onBack}>Back</button>
  <button className="button button-primary" disabled={busy || !ready} onClick={onRun}>{busy?'Running…':result?'Rerun task':'Run task'}</button>
  {result && <p>Rerunning replaces this result and invalidates all later tasks.</p>}
  {showTabs && <div role="tablist" aria-label="Generation and validation outputs">
   {outputs.map((item,index)=><button key={index} id={'output-tab-'+index} aria-controls="task-output-panel" role="tab" aria-selected={Math.min(tab,outputs.length-1)===index} className="button button-secondary" onClick={()=>setTab(index)}>{index===0?'Rule generation':index===1?'Rule validation':item.title}</button>)}
  </div>}
  <div id="task-output-panel" role={showTabs?'tabpanel':undefined} aria-labelledby={showTabs?'output-tab-'+Math.min(tab,outputs.length-1):undefined}>
   <ResultViewer key={showTabs?tab:'final'} result={showTabs?outputs[Math.min(tab,outputs.length-1)]:result?.result} />
  </div>
  {result && task.hitl && <FeedbackPanel reviewKey={task.id+':'+result.version} busy={busy}
    onFeedback={feedback=>onReview(feedback,'revise')} onApprove={()=>onReview('','approve')} />}
  {complete && task.stage < 9 && <button className="button button-primary" disabled={busy} onClick={onNext}>Continue →</button>}
  {complete && task.stage === 9 && <p>Workflow completed.</p>}
 </section>;
}
