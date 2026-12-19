'use strict';
(()=>{
const $=id=>document.getElementById(id), root=location.pathname.replace(/\/?$/,'/'), store='pick22:'+root;
let selected='',browser='',old='',saving=false, words='';
function receipt(message,bad=false){$('receipt').textContent=message;$('receipt').className=bad?'bad':''}
function display(){
 for(const el of $('cards').children)el.setAttribute('aria-pressed',el.dataset.k===selected);
 $('cast').textContent=!selected?'先选一款':(old?'更新我的选择 · ':'投给 ')+selected+' 款';
 $('cast').disabled=!selected||saving||!!old&&(old===selected&&words===$('words').value);
}
async function json(path,params){
 const r=await fetch(root+path,params),b=await r.json(); if(!r.ok)throw Error(b.error||'投票页暂时无法打开'); return b
}
async function load(){
 const m=await json('meta');
 document.title=m.theme+' · 你会选哪款'+m.product+'？';
 $('round').textContent=(m.demo?'模拟演练 · ':m.local?'现场试投 · ':'朋友试选 · ')+'第 '+m.seq+' 轮';
 $('where').textContent=m.theme+' · '+m.product+'　'+m.size.width+' × '+m.size.height+' mm';
 if(m.closed){receipt('这一轮已经结束，谢谢你来帮忙选款。');return}
 try{
  browser=localStorage.getItem(store);
  if(!browser){browser=Array.from(crypto.getRandomValues(new Uint8Array(16)),x=>x.toString(16).padStart(2,'0')).join('');localStorage.setItem(store,browser)}
  old=selected=localStorage.getItem(store+'-k')||'';
 }catch(e){receipt('请允许此网页保存本轮投票标记后再试',true);return}
 for(const k of 'ABC'){
  const b=document.createElement('button');b.type='button';b.className='design';b.dataset.k=k;
  const frame=document.createElement('div');frame.className='picture';const img=new Image();img.src=root+k+'.svg';img.alt=m.options[k];frame.append(img);
  const key=document.createElement('b'),caption=document.createElement('span');key.textContent=k;caption.textContent=m.options[k];
  b.append(frame,key,caption);
  b.onclick=()=>{if(selected===k){$('detail').src=img.src;$('large').showModal();return}selected=k;receipt('');display()};
  $('cards').append(b);
 }
 if(old)receipt('已选 '+old+' 款。再次提交将替换原选择和留言');
 $('close').onclick=()=>$('large').close();
 $('words').oninput=display;
 $('ballot').hidden=false;display();
}
$('ballot').onsubmit=async e=>{
 e.preventDefault();if(saving||!selected)return;
 const note=$('words').value,choice=selected;saving=true;display();
 try{
  await json('vote',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({browser,choice,note})});
  words=note;old=choice;localStorage.setItem(store+'-k',choice);
  receipt('谢谢你，已记下 '+choice+' 款'+(note.trim()?'和你的留言':'')+'。');
 }catch(e){receipt(e.message||'暂时无法提交，请稍后再试',true)}
 finally{saving=false;display()}
};
load().catch(e=>receipt(e.message||'无法连接投票页',true));
})();
