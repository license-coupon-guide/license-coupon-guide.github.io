(()=>{
'use strict';
for (const button of document.querySelectorAll('[data-copy]')) {
 button.addEventListener('click', async () => {
  const value=button.dataset.copy; const status=document.querySelector('.copy-status');
  try { if (!navigator.clipboard) throw new Error('clipboard'); await navigator.clipboard.writeText(value); status.textContent='시크릿코드 e7288을 복사했습니다.'; }
  catch {const range=document.createRange();range.selectNodeContents(document.getElementById('secret-code')); const sel=window.getSelection();sel.removeAllRanges();sel.addRange(range);status.textContent='코드를 선택했습니다. 복사하여 사용하세요.';}
 });
}
const filters=document.querySelector('.filter-bar');
if(filters){
 filters.hidden=false;let category='all';const query=document.querySelector('#post-search');const cards=[...document.querySelectorAll('.post-card')];const empty=document.querySelector('#post-empty');
 const apply=()=>{let count=0;let q=query.value.trim().toLocaleLowerCase('ko');for(const card of cards){const match=(category==='all'||card.dataset.category===category)&&card.textContent.toLocaleLowerCase('ko').includes(q);card.hidden=!match;if(match)count++;}empty.hidden=count!==0;};
 for(const button of filters.querySelectorAll('[data-filter]'))button.addEventListener('click',()=>{category=button.dataset.filter;for(const b of filters.querySelectorAll('[data-filter]'))b.setAttribute('aria-pressed',String(b===button));apply();});
 query.addEventListener('input',apply);
}

})();

// Progressive enhancement: all profiles stay visible when JS is unavailable.
for (const widget of document.querySelectorAll('[data-faculty]')) {
 const tablist=widget.querySelector('[role="tablist"]');
 const tabs=[...tablist.querySelectorAll('[role="tab"]')];
 const panels=tabs.map(t=>document.getElementById(t.getAttribute('aria-controls')));
 if(!panels.every(Boolean)) continue;
 const activate=(idx,focus=false)=>{tabs.forEach((tab,i)=>{tab.setAttribute('aria-selected',String(i===idx));tab.tabIndex=i===idx?0:-1;panels[i].hidden=i!==idx;panels[i].setAttribute('role','tabpanel');});if(focus)tabs[idx].focus();};
 tabs.forEach((tab,i)=>{tab.addEventListener('click',()=>activate(i));tab.addEventListener('keydown',event=>{let next=i;switch(event.key){case 'ArrowRight':next=(i+1)%tabs.length;break;case 'ArrowLeft':next=(i+tabs.length-1)%tabs.length;break;case 'Home':next=0;break;case 'End':next=tabs.length-1;break;default:return;}event.preventDefault();activate(next,true);});});
 activate(0);tablist.hidden=false;
}
