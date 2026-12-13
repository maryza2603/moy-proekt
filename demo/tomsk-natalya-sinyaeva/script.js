const menuButton=document.querySelector('.menu-toggle');
const navigation=document.querySelector('#navigation');
function closeMenu(){navigation.classList.remove('open');menuButton.setAttribute('aria-expanded','false');}
menuButton.addEventListener('click',()=>{const open=menuButton.getAttribute('aria-expanded')!=='true';menuButton.setAttribute('aria-expanded',String(open));navigation.classList.toggle('open',open);});
navigation.querySelectorAll('a').forEach(a=>a.addEventListener('click',closeMenu));
document.addEventListener('click',e=>{if(!e.target.closest('.header'))closeMenu();});
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&menuButton.getAttribute('aria-expanded')==='true'){closeMenu();menuButton.focus();}});
window.matchMedia('(min-width:601px)').addEventListener('change',closeMenu);
const consultationData={individual:{title:'Индивидуальная консультация',copy:'Если Вы хотите обратиться лично, уточните у Натальи, с какими запросами она работает и как проходит первая встреча.',price:'2 000 ₽'},family:{title:'Семейная консультация',copy:'Если Вы ищете семейную консультацию, спросите о формате встречи, участниках и вопросах, с которыми работает специалист.',price:'3 000 ₽'}};
const tabs=[...document.querySelectorAll('[role="tab"]')];
function selectTab(tab){const data=consultationData[tab.dataset.kind];tabs.forEach(t=>{const selected=t===tab;t.setAttribute('aria-selected',String(selected));t.tabIndex=selected?0:-1;});document.querySelector('#consultation-panel').setAttribute('aria-labelledby',tab.id);document.querySelector('#consult-title').textContent=data.title;document.querySelector('#consult-copy').textContent=data.copy;document.querySelector('#consult-price').textContent=data.price;}
tabs.forEach((tab,index)=>{tab.addEventListener('click',()=>selectTab(tab));tab.addEventListener('keydown',e=>{let next;if(e.key==='ArrowRight')next=(index+1)%tabs.length;else if(e.key==='ArrowLeft')next=(index+tabs.length-1)%tabs.length;else if(e.key==='Home')next=0;else if(e.key==='End')next=tabs.length-1;else return;e.preventDefault();selectTab(tabs[next]);tabs[next].focus();});});
