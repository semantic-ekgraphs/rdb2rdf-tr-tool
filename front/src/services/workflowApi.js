const BASE = (import.meta.env?.VITE_FASTAPI_URL || 'http://127.0.0.1:8000').replace(/\/$/, '');
async function request(url, options) {
 const response = await fetch(BASE + url, options);
 const data = await response.json().catch(()=>({}));
 if (!response.ok) { const error = new Error(typeof data.detail === 'string' ? data.detail : 'Unable to process the request.'); error.status=response.status; throw error; }
 return data;
}
function post(url, data) { return request(url, {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(data)}); }
export function executeTask1(file1,file2) {
 const body=new FormData(); body.append('file1',file1); body.append('file2',file2);
 return request('/r2rml-to-tr/metadata-extraction/', {method:'POST',body});
}
export function executeTask(task, previous) {
 const body = task.id === 'task2' ? {task1Result:previous} : task.id === 'task3' ? {task2Result:previous} : {session_id:previous.session_id};
 return post(task.endpoint,body);
}
export function reviewTask(task,result,feedback,action) {
 const prefix=task.endpoint.split('/')[1];
 return post('/'+prefix+'/tasks/'+task.id+'/review/', {session_id:result.session_id,version:result.version,feedback,action});
}
export function getReviewState(session,task) {
 return request('/'+task.endpoint.split('/')[1]+'/hitl/?'+new URLSearchParams({session_id:session,task_id:task.id}));
}

export function rerunTask(task, result) {
 return post("/"+task.endpoint.split("/")[1]+"/tasks/"+task.id+"/rerun/", {session_id:result.session_id,version:result.version});
}
