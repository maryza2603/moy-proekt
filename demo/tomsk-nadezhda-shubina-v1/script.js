
const menu=document.querySelector('.menubtn'),nav=document.querySelector('.nav');
menu.addEventListener('click',()=>{const open=menu.getAttribute('aria-expanded')!=='true';menu.setAttribute('aria-expanded',String(open));nav.classList.toggle('is-open',open)});
nav.addEventListener('click',e=>{if(e.target.closest('a')){menu.setAttribute('aria-expanded','false');nav.classList.remove('is-open')}});
document.addEventListener('keydown',e=>{if(e.key==='Escape'){nav.classList.remove('is-open');menu.setAttribute('aria-expanded','false')}});
const formats=JSON.parse(document.getElementById('formats-data').textContent);const tabs=[...document.querySelectorAll('[role=tab]')];
function select(i){tabs.forEach((b,j)=>{b.setAttribute('aria-selected',String(i===j));b.tabIndex=i===j?0:-1});const f=formats[i];document.getElementById('format-title').textContent=f[1];document.getElementById('format-copy').textContent=f[4];document.getElementById('format-price').textContent=f[3];document.getElementById('format-duration').textContent=f[2];document.getElementById('format-panel').setAttribute('aria-labelledby','format-tab-'+i);}
tabs.forEach((b,i)=>{b.addEventListener('click',()=>select(i));b.addEventListener('keydown',e=>{let j;if(e.key==='ArrowRight')j=(i+1)%tabs.length;else if(e.key==='ArrowLeft')j=(i+tabs.length-1)%tabs.length;else if(e.key==='Home')j=0;else if(e.key==='End')j=tabs.length-1;if(j!==undefined){e.preventDefault();select(j);tabs[j].focus()}})});
