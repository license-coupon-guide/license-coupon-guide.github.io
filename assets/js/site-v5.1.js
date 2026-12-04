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
