/* Review generated text before changing a resume. No provider credentials stored here. */
(function(root){
  const summaryHeading = line => /^(?:(?:professional|career|personal|executive)\s+)?(?:summary|profile|objective)\s*:?$/i.test(line.trim());
  function summaryTarget(resume, isHeading){
    const lines=resume.split('\n');
    const matches=lines.map((line,i)=>summaryHeading(line)?i:-1).filter(i=>i>0);
    if(matches.length>1) throw Error('Multiple summary sections found. Select the intended text and use AI-assisted rewrite instead.');
    if(matches.length){
      const i=matches[0]; let end=i+1;
      while(end<lines.length&&!isHeading(lines[end]))end++;
      return {lines,start:i+1,end,existing:true};
    }
    let i=lines.findIndex((line,i)=>i>0&&isHeading(line));
    if(i<0) throw Error('Add a SUMMARY heading or another recognised section heading before applying a summary.');
    return {lines,start:i,end:i,existing:false};
  }
  function applySummary(resume,text,isHeading){
    const target=summaryTarget(resume,isHeading);
    let clean=text.trim();
    if(summaryHeading(clean.split('\n')[0]))clean=clean.split('\n').slice(1).join('\n').trim();
    if(!clean)throw Error('The summary cannot be empty.');
    const {lines,start,end,existing}=target;
    const before=lines.slice(0,start).join('\n').trimEnd();
    const after=lines.slice(end).join('\n');
    return before+(existing?'\n':'\n\nSUMMARY\n')+clean+(after?'\n\n'+after:'');
  }
  function applySelection(resume,start,end,text){
    if(!Number.isInteger(start)||!Number.isInteger(end)||start<0||end>resume.length||start>=end||!resume.slice(start,end).trim())throw Error('Select text to replace first.');
    if(!text.trim())throw Error('The replacement cannot be empty.');
    return resume.slice(0,start)+text.trim()+resume.slice(end);
  }
  function verifyDraft(current,original){if(current!==original)throw Error('Your resume changed after generation. Generate a new suggestion to avoid overwriting edits.');}
  const helpers={summaryTarget,applySummary,applySelection,verifyDraft};
  if(typeof module!=='undefined'&&module.exports){module.exports=helpers;return;}
  const originalRequest=requestAI;
  let generating=false;
  function review(task,output,text,snapshot,target){
    const panel=document.createElement('section');panel.className='ai-apply-panel';
    panel.innerHTML=`<h3>Review AI suggestion</h3><p class="notice">${task==='summary'?'Replace the existing summary or insert a new SUMMARY section.':'Replace only the text you selected before generating.'} Review every claim before applying.</p><label>Original content<textarea readonly rows="4" class="ai-original"></textarea></label><label>Suggested content (editable)<textarea rows="6" class="ai-suggestion"></textarea></label><div class="row ai-actions"><button type="button" class="primary ai-accept">Apply to CV</button><button type="button" class="ai-discard">Discard</button></div><p class="notice ai-apply-status" role="status"></p>`;
    const old=panel.querySelector('.ai-original'), edit=panel.querySelector('.ai-suggestion'), status=panel.querySelector('.ai-apply-status');
    old.value=task==='summary'?(target.existing?target.lines.slice(target.start,target.end).join('\n').trim():'No existing summary — a new section will be inserted.'):snapshot.slice(target.start,target.end);
    edit.value=text;
    panel.querySelector('.ai-discard').onclick=()=>{output.replaceChildren();toast('Suggestion discarded');};
    panel.querySelector('.ai-accept').onclick=()=>{
      try{
        verifyDraft(state.resume,snapshot);
        const next=task==='summary'?applySummary(snapshot,edit.value,isSection):applySelection(snapshot,target.start,target.end,edit.value);
        if(!confirm('Apply this text to your CV? Confirm that all claims are accurate. Your original will be saved as a version.'))return;
        state.versions.unshift({date:new Date().toLocaleString()+' · Before AI edit',resume:snapshot,template:state.template});
        state.versions=state.versions.slice(0,30);
        setResume(next);toast('AI suggestion applied. Use Undo to restore.');
      }catch(e){status.textContent=e.message;}
    };
    const message=output.textContent;
    output.textContent=message.startsWith(text)?message.slice(text.length).trim():message;
    output.append(panel);
  }
  requestAI=async function(task,output,extra={}){
    if(!['summary','rewrite'].includes(task))return originalRequest(task,output,extra);
    if(generating){toast('An AI generation is already running.');return;}
    const snapshot=state.resume;let target;
    if(!snapshot.trim()){toast('Add resume content first.');return;}
    try{
      if(task==='summary')target=summaryTarget(snapshot,isSection);
      else{
        const editor=$('#resume');if(!editor)throw Error('Open Resume Studio before rewriting.');target={start:editor.selectionStart,end:editor.selectionEnd};
        if(!snapshot.slice(target.start,target.end).trim())throw Error('Highlight the bullet points or paragraph you want to rewrite in the CV editor first.');
        if(target.start===0&&target.end===snapshot.length)throw Error('Select only the bullet points or paragraph to rewrite, not the entire CV.');
        extra={...extra,resume:snapshot.slice(target.start,target.end)};
      }
    }catch(e){output.textContent=e.message;toast(e.message);return;}
    generating=true;
    try{
      const text=await originalRequest(task,output,extra);
      if(text&&output.isConnected){review(task,output,text,snapshot,target);}
      return text;
    }finally{generating=false;}
  };
  const originalRender=render;
  render=function(){originalRender();const button=$('#aiRewrite');if(button){button.textContent='AI-assisted rewrite selection';button.title='Highlight a paragraph or bullet points in the resume editor first';const hint=document.createElement('p');hint.className='notice ai-selection-hint';hint.textContent='Highlight the bullet points or paragraph you want to rewrite, then select AI-assisted rewrite selection.';button.closest('.ai-actions')?.before(hint);}};
  render();
})(typeof globalThis!=='undefined'?globalThis:this);
