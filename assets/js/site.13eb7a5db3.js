(()=>{
'use strict';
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

// Catalog filters enhance the server-rendered list; no JS required for content.
(()=>{const panel=document.querySelector('.course-filters');const cards=[...document.querySelectorAll('[data-course-category]')];const counter=document.querySelector('#course-count');if(panel&&cards.length){panel.hidden=false;const choose=(key)=>{let n=0;for(const card of cards){const show=key==='all'||card.dataset.courseCategory===key;card.hidden=!show;if(show)n++}for(const b of panel.querySelectorAll('[data-course-filter]'))b.setAttribute('aria-pressed',String(b.dataset.courseFilter===key));if(counter)counter.textContent=`${n}개 상품군`;};for(const b of panel.querySelectorAll('[data-course-filter]'))b.addEventListener('click',()=>choose(b.dataset.courseFilter));for(const a of document.querySelectorAll('[data-pick]'))a.addEventListener('click',()=>choose(a.dataset.pick));for(const a of document.querySelectorAll('a[href^="#course-"]'))a.addEventListener('click',()=>choose('all'));choose('all');}const today=new Intl.DateTimeFormat('en-CA',{timeZone:'Asia/Seoul',year:'numeric',month:'2-digit',day:'2-digit'}).formatToParts(new Date());const val=today.filter(p=>['year','month','day'].includes(p.type)).reduce((a,p)=>(a[p.type]=p.value,a),{});const iso=`${val.year}-${val.month}-${val.day}`;for(const node of document.querySelectorAll('[data-event-end]')){if(!node.dataset.eventEnd||iso>node.dataset.eventEnd)node.hidden=true;}})();
