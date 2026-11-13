import { useState } from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';

function textOutput(result) {
 let value = result?.output ?? result?.raw ?? result;
 if (value && typeof value === 'object' && typeof value.raw === 'string') value = value.raw;
 return typeof value === 'string' ? value : JSON.stringify(value, null, 2);
}
export default function ResultViewer({ result, title = 'Task result' }) {
 const [expanded, setExpanded] = useState(false);
 if (result == null) return <div className="empty-result">The result will appear here after execution.</div>;
 const text = textOutput(result).replace(/<channel>\s*\|>/gi, '\n').trim();
 const filename = (result.filename || 'task-result').replace(/\.[^.]+$/, '') + '.md';
 return <section className={`result-panel ${expanded ? 'expanded' : ''}`}>
  <div className="result-panel-header"><h3>{title}</h3><div className="result-actions">
   <button className="button button-light button-small" onClick={()=>setExpanded(v=>!v)}>{expanded?'Collapse':'Expand'}</button>
   <button className="button button-light button-small" onClick={()=>navigator.clipboard?.writeText(text)}>Copy</button>
   <button className="button button-light button-small" onClick={()=>{
    const url=URL.createObjectURL(new Blob([text],{type:'text/markdown;charset=utf-8'}));
    const a=document.createElement('a');a.href=url;a.download=filename;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
   }}>Export Markdown</button>
  </div></div>
  <article className="markdown-output" style={expanded?{maxHeight:'none',overflow:'visible'}:undefined}>
   <ReactMarkdown remarkPlugins={[remarkGfm]} components={{table: ({node, ...props}) => <div className="markdown-table-scroll" tabIndex={0} role="region" aria-label="Result table"><table {...props} /></div>}}>{text}</ReactMarkdown>
  </article>
 </section>;
}
