'use strict';
(()=>{
const $=id=>document.getElementById(id);
const esc=s=>String(s??'').replace(/[&<>"']/g,w=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[w]));
const ids=['note','friends','data','revise'], keys=['views','likes','saves','shares','comments'], labels=['浏览','点赞','收藏','分享','评论'];
const series={A:'街角线描',B:'老街花砖',C:'旅行纪念章'}, fields={palette:'整组配色',light:'A 款光线',tile:'B 款花纹',badge:'C 款图案',resize:'成品尺寸'};
const choices={palette:['松绿','赭红','靛蓝','梅紫'],light:['清晨','斜阳','明月'],tile:['海棠','菱花','涟漪'],badge:['渡轮','单车','风筝'],resize:['增大','缩小']};
let r,tab='note',working=false,interval,noteUI,timer,historyItems=[],dirty=false;
const drafts=new Map();
function saveDraft(k,d){drafts.set(k,d);try{sessionStorage.setItem('draft22:'+k,JSON.stringify(d))}catch{}}
function getDraft(k){try{return drafts.get(k)??JSON.parse(sessionStorage.getItem('draft22:'+k))}catch{return drafts.get(k)}}
const hash=()=>ids.includes(location.hash.slice(1))?location.hash.slice(1):'note';
const preview=(row,k)=>'/v22/'+row.id+'/'+k+'.svg';
const fmt=v=>v==null?'—':v.toLocaleString('zh-CN');
const timestamp=s=>s?s.slice(5,16).replace('T',' '):'';
const stamp=r=>r.demo?'模拟演练':'独立记录';
function say(text,bad=false){
 clearTimeout(timer);$('flash').textContent=text;$('flash').className=bad?'bad':'';$('flash').hidden=false;
 timer=setTimeout(()=>$('flash').hidden=true,4500)
}
async function api(p){
 const res=await fetch('/api/studio',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(p)});
 const body=await res.json();if(!res.ok)throw Error(body.error||'请检查服务');return body
}
function jump(id,t=tab){return run({op:'get',id},t)}
function productTitle(row){return esc(row.theme)+' · '+row.productLabel}
function timeLabel(s){return ['','1 小时','6 小时','24 小时'][s.phase]||timestamp(s.time)}
function signal(s){
 const a=s.xhs,b=s.friends;
 if(a.lead&&b.lead)return a.lead===b.lead?'两边都更常选 '+a.lead+' 款，先验证大家为什么选它':'小红书偏向 '+a.lead+'，投票页偏向 '+b.lead+'。两边意见不同，分开追问原因';
 if(!a.n&&!b.n)return '暂无明确选款。先问大家会选 A、B 还是 C';
 if(a.tie||b.tie)return '有并列款式。下一轮只改变一个细节，再看选择是否变化';
 return (a.lead?'小红书':'投票页')+'暂时偏向 '+(a.lead||b.lead)+' 款。另一边还没有明确选择';
}
function strip(row){
 return '<div class="strip">'+Object.entries(series).map(([k,v])=>`<div><div class="art"><img alt="${v}" src="${preview(row,k)}"></div><span><b>${k}</b> ${v}</span></div>`).join('')+'</div>'
}
function hdr(){
 const latest=r.rounds.at(-1);
 $('name').textContent=r.theme+' · '+r.productLabel;
 $('mark').textContent='第 '+r.seq+' 轮　/　'+r.plan.palette+'　'+r.size.width+' × '+r.size.height+' mm'+(r.closed?'　已结束':'');
 $('product').value=r.product;$('product').disabled=r.demo;
 $('resume').href='/?resume='+r.id;
 $('history').innerHTML=historyItems.map(it=>`<option value="${it.id}" ${it.id===r.id?'selected':''}>${it.demo?'演练 · ':''}${productTitle(it)} · V${it.seq} · ${it.plan.palette} · ${timestamp(it.created)}</option>`).join('');
 $('sandbox').hidden=!r.demo;
 $('sandbox').innerHTML=r.demo?`<strong>模拟演练</strong><span>互动数和小红书留言是示例，试投和改版另存。本轮不计入正式记录</span><button class="soft" data-act="again">再演一次</button><button class="soft" data-act="exit">回到正式记录</button>`:'';
 if(r.seq!==latest.seq)$('mark').textContent+='　历史版本';
}
async function run(action,t,feedback=''){
 if(working)return;
 working=true;
 document.body.classList.add('waiting');
 if(['publish','sync'].includes(action.op)||action.op==='toggle'&&r?.cloud)say('正在核对本轮公网数据…');
 try{
  let next;
  try{next=await api(action)}
  catch(err){
   if(action.op!=='sync'||!r?.cloud)throw err;
   next=await api({op:'get',id:r.id});feedback='同步未成功，显示上次保存的记录';
  }
  if(action.op==='get'&&t==='data'&&next.cloud&&(!r||next.id!==r.id)){
    try{next=await api({op:'sync',id:next.id})}
    catch{feedback='同步未成功，显示上次保存的记录'}
  }
  historyItems=(await api({op:'list'})).items;
  if(!historyItems.some(v=>v.id===next.id))historyItems.unshift(next);
  r=next;dirty=false;
  $('init').hidden=true;$('app').hidden=false;hdr();view(t);
  if(feedback)say(action.op==='publish'&&!r.siteReady?'已登记，公网还需核对，请同步后再分享':feedback)
 }catch(e){
  if(!r)$('init').innerHTML=esc(e.message)+'　<a href="/">回设计台重新生成</a>';
  else say(e.message,true)
 }finally{working=false;document.body.classList.remove('waiting')}
}
function view(t){
 clearInterval(interval);noteUI?.destroy?.();noteUI=null;
 tab=ids.includes(t)?t:'note';
 history.replaceState(null,'','/studio?round='+r.id+'#'+tab);
 document.querySelectorAll('[data-tab]').forEach(e=>e.setAttribute('aria-pressed',e.dataset.tab===tab));
 for(const id of ids){$(id).hidden=id!==tab;$(id).replaceChildren()}
 if(tab==='note')note();if(tab==='friends')friends();if(tab==='data')board();if(tab==='revise')revision();
 window.scrollTo(0,0)
}
function note(){
 $('note').innerHTML=`<div class="row intro"><p>用这轮三张原稿做一组图文。发帖后，把去掉身份信息的反馈带回来</p>
 <div class="buttons">${r.demo||r.closed?'':'<button class="soft" data-act="record">录入真实反馈</button>'}<button class="primary" data-act="simulate">模拟发布，看反馈 →</button></div></div><div id="rednote"></div>`;
 if(!window.Note22){$('rednote').textContent='图文模块未就绪，请稍后刷新';return}
 noteUI=window.Note22.mount($('rednote'),{design:r.design,product:r.product,round:r.seq});
 const root=$('rednote'),theId=r.id,draft=getDraft(theId)||{};
 const select=k=>root.querySelector('[data-n22="'+k+'"]');
 if(!select('title'))return;
 const angle=()=>select('tone1').getAttribute('aria-pressed')==='true'?1:0;
 const restore=()=>{for(const key of ['title','body','tags'])if(draft[angle()]?.[key]!=null){
    const f=select(key);f.value=draft[angle()][key];f.dispatchEvent(new Event('input'));
 }};
 if(draft.tone===1)select('tone1').click();restore();
 root.addEventListener('input',e=>{
   const k=e.target.dataset.n22;if(!['title','body','tags'].includes(k))return;
   draft[angle()]={...draft[angle()],[k]:e.target.value};draft.tone=angle();saveDraft(theId,draft);
 });
 root.addEventListener('click',e=>{if(/^tone[01]$/.test(e.target.dataset.n22)){draft.tone=angle();saveDraft(theId,draft);restore()}})
}
function friends(){
 const link=new URL(r.path,location.href).href;
 const canShare=!!r.siteReady&&!r.closed;
 const mk=r.id+(r.cloud?':public':':private');
 const message=`我在做一组「${r.theme}」的${r.productLabel}，想请你帮忙做个选择。街角线描 A、老街花砖 B、旅行纪念章 C，你会把哪一款带回家？\n\n点开图选一款，再留一句最想改的地方。第 ${r.seq} 轮，就看这三张 ↓\n${link}`;
 $('friends').innerHTML=`<div class="pair"><article class="invite"><span class="kicker">给朋友的选款邀请　/　V${r.seq}</span><h2>你会带哪款回家？</h2>${strip(r)}<div class="rule"></div><p>每个浏览器保留一票，可改选、留言。朋友看不到别人的留言或设计后台</p></article>
 <article><div class="row"><h2>朋友圈文案</h2><span class="flag">${r.closed?'已结束':canShare?'公网链接已核验':r.cloud?'待复验':'本机预览'}</span></div>
 <textarea id="moments" rows="7" maxlength="700">${esc(getDraft(mk)??message)}</textarea>
 <div class="url"><input aria-label="投票链接" id="address" readonly value="${esc(link)}"><button class="link" data-act="link" ${r.cloud&&!canShare?'disabled':''}>复制链接</button></div>
 <div class="buttons"><a class="primary" href="${esc(link)}" target="_blank" rel="noopener">打开投票页 ↗</a><button class="soft" data-act="copy" ${r.cloud&&!canShare?'disabled':''}>${r.local?'复制本机草稿':'复制文案和网址'}</button></div>
 <p class="caution">${r.closed?'本轮已结束，重新开放后才能投票。':r.local?'当前链接仅限这台电脑，请勿直接发给异地朋友。公开部署后再转发可访问的网址。':!r.siteReady?'还未核对公网地址，请同步后再转发。':'拿到链接的人均能投票，留言不会显示在投票页。'}</p>
 </article></div>${r.demo?'':r.cloud?`<article class="row listen">${r.shareQR&&!r.closed?'<div id="publicQR">'+r.shareQR+'</div>':''}<div class="local-note"><h3>公网收票中 · 上次同步 ${timestamp(r.synced)}</h3><p>本机试票不计入公网反馈。需核对最新留言时，请同步本轮</p>${r.shareQR&&!r.closed?'<button data-act="qr" class="link">保存投票二维码 PNG</button>':''}</div><button class="primary" data-act="sync">同步公网反馈</button></article>`:r.closed?'':'<article class="row listen"><div class="local-note"><h3>发给异地朋友</h3><p>仅公开本轮三张预览、主题和尺寸。不公开后台、试票或留言，也不会代发朋友圈</p></div><button class="primary" data-act="publish">生成公网投票链接</button></article>'}<article id="room" class="row listen" hidden></article><article class="row listen"><div><strong id="live">本轮已收 ${r.summary.friends.n} 票</strong><p>仅统计此版本。换浏览器可能重复投票</p></div><div class="buttons"><button class="soft" data-act="toggle">${r.closed?'重新开放':'结束投票'}</button><button class="primary" data-act="board">查看反馈 →</button></div></article>`;
 $('moments').oninput=()=>saveDraft(mk,$('moments').value);
 if(r.cloud){if(r.closed)$('friends').querySelectorAll('.listen h3').forEach(el=>el.textContent='公网投票已结束');return}
 lan('lanStatus');
 interval=setInterval(async()=>{if(document.hidden||working)return;const id=r.id;if($('scan'))lan('lanStatus');try{let f=await api({op:'get',id});if(tab==='friends'&&id===r.id&&$('live'))$('live').textContent='本轮已收 '+f.summary.friends.n+' 票'}catch{}},4000)
}
async function lan(op){
 const uid=r.id;
 if(op==='lanOn'&&!confirm('仅在可信 Wi-Fi 使用。将向同网访客开放这一轮的三幅图、试选和匿名留言，20 分钟后停止。开启后若有上一场同网服务将关闭。确定开启吗？'))return;
 try{
  const res=await api({op,id:uid});
  if(tab!=='friends'||!$('room')||uid!==r.id||r.closed)return;
  $('room').hidden=false;
  if(res.active){
    if(!$('scan'))$('room').innerHTML='<div id="scan">'+res.qr+'</div><div class="local-note"><h3>请连同一 Wi-Fi 扫码</h3><p>只开放本轮图稿和投票，需保持本机运行。场地网络可能禁止设备互访</p><input readonly aria-label="同网链接" id="lanurl"><p id="expires"></p></div><button data-act="lanOff" class="soft">关闭同网分享</button>';
    $('lanurl').value=res.url;
    $('expires').textContent='剩余约 '+Math.ceil(res.seconds/60)+' 分钟 · 不适合异地转发';
  }else{
   $('room').innerHTML='<div class="local-note"><h3>现场朋友也能用手机选</h3><p>在可信的同一 Wi-Fi 下，手动开启 20 分钟扫码试选。只分享这三张图与投票入口，不开放设计后台</p></div><button class="soft" data-act="lanOn">'+(res.other?'切换到本轮同网分享':'开启同网扫码')+'</button>';
  }
 }catch(e){say(e.message,true)}
}
function chart(title,line,unit,sub){
 return `<article><div class="row"><h3>${title}</h3><span class="fine">${line.n} ${unit}</span></div><p class="fine">${sub}</p><div class="bars">${Object.keys(series).map(k=>`<div><b>${k}</b><span>${series[k]}</span><i><em style="width:${line.n?100*line.counts[k]/line.n:0}%"></em></i><strong>${line.counts[k]}</strong></div>`).join('')}</div></article>`
}
function record(s){
 return `<details class="formbox" id="inputBox"><summary>录入小红书真实数据与留言</summary><form id="metrics">
 <p>手工输入最新累计数。未知可留空。每次保存新快照，历史快照不重复相加</p>
 <div class="numbers">${keys.map((k,n)=>`<label>${labels[n]}<input name="${k}" type="number" inputmode="numeric" min="0" max="100000000" step="1" placeholder="未知" value="${s?.[k]??''}"></label>`).join('')}</div>
 <label>去掉昵称、电话和链接。每行一条，明确选款的在行首写 A、B 或 C
 <textarea name="lines" rows="4" placeholder="B 希望再试一个蓝色版本&#10;A 喜欢这盏街灯">${esc((s?.lines||[]).join('\n'))}</textarea></label>
 <button class="primary" type="submit">保存本次记录</button></form></details>`
}
function board(){
 const s=r.snapshots[0], info=r.summary;
 const inter=s&&keys.slice(1).every(k=>s[k]!=null)&&s.views>0?(keys.slice(1).reduce((n,k)=>n+s[k],0)*100/s.views).toFixed(1)+'%':'—';
 const old=r.snapshots[1];
 $('data').innerHTML=`<div class="row intro"><div><strong>${r.demo?'小红书 · 模拟发布后的表现':'小红书 · 手工录入'}</strong><p>${s?'本轮最近一次记录　'+timeLabel(s):'尚未录入。横线代表未知，平台未连接'}</p></div>
 <div class="buttons">${r.demo?[1,2,3].map(n=>`<button class="${s?.phase===n?'primary':'soft'}" data-phase="${n}">${['1 小时','6 小时','24 小时'][n-1]}</button>`).join(''):'<button class="soft" data-act="simulate">看模拟数据</button>'}<button class="soft" data-act="refresh">${r.cloud?'同步公网反馈':'刷新投票'}</button></div></div>
 ${r.demo||r.closed?'':record(s)}
 <article class="metrics">${[...keys,'rate'].map((k,n)=>`<div><label>${labels[n]||'互动率'}</label><b>${k==='rate'?inter:fmt(s?.[k])}</b>${!r.demo&&s?.[k]!=null&&old?.[k]!=null?'<small>较上次 '+(s[k]>=old[k]?'+':'')+fmt(s[k]-old[k])+'</small>':''}</div>`).join('')}</article>
 <p class="fine formula">互动率 =（点赞 + 收藏 + 分享 + 评论）÷ 浏览量。没有完整数据时不计算，互动次数不等于购买人数</p>
 <div class="pair charts">${chart('小红书 · 陌生人',info.xhs,'条明确选款',r.demo?'模拟留言样本':'仅按录入留言的明确选项统计')}${chart('朋友圈 · 投票页',info.friends,'票',r.demo?'本轮演练试投':r.local?'本机及同网试选记录':'公网同步 '+timestamp(r.synced)+' · 仅本轮')}</div>
 <div class="call"><div><span class="kicker">下一轮试什么</span><h3>${signal(info)}</h3><p>${info.ideas.length?reason(info.ideas[0]):'先看原话，选一个可验证的改动。没有证据时只记录假设'}</p></div><button class="primary" data-act="revise">看建议，做下一版 →</button></div>
 <article><div class="row"><h2>留言与选款</h2><button class="soft" data-act="export">导出本轮记录</button></div>
 <div class="comments">${info.rows.length?info.rows.map(v=>`<div><span class="chip ${v.source}">${v.source==='xhs'?(r.demo?'模拟笔记':'笔记录入'):(r.local?'现场试投':'朋友圈')}</span><b>${v.choice||'—'}</b><span>${esc(v.note)||'只投票，未留言'}</span><small>${timestamp(v.created)}</small></div>`).join(''):'<p>还没有留言。打开朋友圈试选页即可投票</p>'}</div>
 ${r.snapshots.length>1?`<details><summary>查看本轮小红书快照（最近 ${r.snapshots.length} 次）</summary>${r.snapshots.map(s=>'<p>'+timeLabel(s)+'　'+keys.map((k,i)=>labels[i]+' '+fmt(s[k])).join(' · ')+'</p>').join('')}</details>`:''}</article>`;
 if($('metrics')){
  $('metrics').oninput=()=>dirty=true;
  $('metrics').onsubmit=e=>{
   e.preventDefault();const form=new FormData(e.target);
   const values=Object.fromEntries(keys.map(k=>[k,form.get(k)===''?null:Number(form.get(k))]));
   values.lines=form.get('lines').split(/\r?\n/).map(v=>v.trim()).filter(Boolean);
   run({op:'record',id:r.id,values},'data','已保存，按最新一份快照分析')
  }
 }
}
function actionLabel(i){
 return i.field==='resize'?'三款尺寸同步'+i.value+' 10%':fields[i.field]+'改为「'+i.value+'」'
}
function reason(i){return '小红书 '+i.xhs+' 条、投票页 '+i.friends+' 条留言提及相关偏好。可试 '+actionLabel(i)}
function chip(row){
 return `<div class="version"><div class="row"><span class="kicker">V${row.seq}　${row.plan.palette} · ${row.size.width} × ${row.size.height} mm</span>${row.id===r.id?'<span class="flag">当前</span>':'<button data-round="'+row.id+'" class="link">查看旧版</button>'}</div>${strip(row)}</div>`
}
function revision(){
 const prev=r.previous, b=r.reason, end=r.rounds.at(-1), older=end.id!==r.id;
 const evidence=b?.evidence;
 const countChange=(name,key)=>{
  const cur=r.summary[key],prior=b[key];
  if(!cur.n||!prior.n)return '<p>'+name+'　上一轮 '+prior.n+'，本轮 '+cur.n+'。两轮都有有效选款后才可比较</p>';
  const part=t=>Object.keys(t.counts).map(k=>k+' '+Math.round(t.counts[k]*100/t.n)+'%').join(' · ');
  return '<p>'+name+'　V'+prev.seq+' 共 '+prior.n+' 次（'+part(prior)+'） → V'+r.seq+' 共 '+cur.n+' 次（'+part(cur)+'）</p>'
 };
 $('revise').innerHTML=`<div class="row intro"><div><h2>${prev?'改了什么，为什么改':'下一轮，只改一件事'}</h2>
 <p>${b?esc(actionLabel(b))+'。'+(evidence?'改版时有 '+evidence.n+' 条相关留言':'设计者提出的试验')+(b.why?' · '+esc(b.why):''):'保留这轮图稿和原话，生成一组可重新试选的九款新设计'}</p></div>
 <div class="buttons"><a class="soft" href="/?resume=${r.id}">回设计台下载 V${r.seq}</a><button class="primary" data-act="friends">邀请本轮试选 ↗</button></div></div>
 ${prev?`<div class="pair compare">${chip(prev)}${chip(r)}</div><article class="delta"><h3>选款占比 · 按渠道比较</h3>${countChange('小红书','xhs')}${countChange('投票页','friends')}<small>上轮取改版时的记录。样本与触达可能不同，变化不代表销量或因果</small>${evidence?.quotes?.length?'<blockquote>当时的留言　'+evidence.quotes.map(esc).join(' ／ ')+'</blockquote>':''}</article>`:''}
 ${older?`<article class="row"><h3>这轮已留下改版记录</h3><button class="primary" data-round="${end.id}">继续最新的 V${end.seq}</button></article>`:`<div class="pair edit"><article><span class="kicker">从原话找方向</span><h2>${signal(r.summary)}</h2>
 <p>按留言中的颜色、图案、大小等关键词归类。请对照原话再决定，含否定或含义不清的建议请人工判断</p>
 ${r.summary.ideas.length?r.summary.ideas.map((idea,n)=>`<div class="idea"><div class="row"><strong>${actionLabel(idea)}</strong><button class="soft" data-idea="${n}">选这个</button></div><small>小红书 ${idea.xhs} 条 · 投票页 ${idea.friends} 条</small><blockquote>${idea.quotes.map(esc).join(' ／ ')}</blockquote></div>`).join(''):'<div class="idea">还没有匹配到明确偏好。可以从留言里手动提炼一个想法，或先试一次模拟发布</div>'}</article>
 <article class="build"><span class="kicker">设计实验　/　V${r.seq} → V${r.seq+1}</span>
 <h2>下一版试什么？</h2><div class="fields"><select id="field" aria-label="调整的项目">${Object.entries(fields).map(([k,n])=>'<option value="'+k+'">'+n+'</option>').join('')}</select><select id="value" aria-label="新的数值"></select></div>
 <p id="effect"></p><textarea id="why" rows="2" maxlength="100" placeholder="选填 · 想验证什么？请勿填入个人信息"></textarea>
 <div id="basis"></div><button class="primary" id="applyRound" data-act="next">生成 V${r.seq+1}，对照两版 →</button>
 <p>会保留原稿、留言和投票。新版有独立链接，从零开始计票。${r.demo?'演练改版继续留在模拟区。':''}</p></article></div>`}`;
 if(!older){
  const init=(idea={field:'palette'})=>{
   $('field').value=idea.field;
   $('value').innerHTML=choices[idea.field].filter(z=>r.plan[idea.field]!==z).map(z=>'<option value="'+z+'">'+z+(idea.field==='resize'?' 10%':'')+'</option>').join('');
   if(idea.value)$('value').value=idea.value;show()
  };
  const show=()=>{
   const f=$('field').value,v=$('value').value,i=r.summary.ideas.find(t=>t.field===f&&t.value===v);
   $('basis').textContent=i?'依据 · '+(r.demo?'模拟演练，':'')+i.n+' 条相关留言':'设计者假设 · 暂无对应留言';
   $('applyRound').dataset.proof=i?'1':'0';
   $('effect').textContent=f==='resize'?'只调本品类的三款成品尺寸，保留出血。':fields[f]+'　'+r.plan[f]+' → '+v+'。'+(f==='palette'?'九款同步更换配色':'只改这一组图案在三类产品上的表现');
  };
  $('field').onchange=()=>init({field:$('field').value});$('value').onchange=show;init(r.summary.ideas[0]);
  for(const b of document.querySelectorAll('[data-idea]'))b.onclick=()=>{init(r.summary.ideas[Number(b.dataset.idea)]);$('field').focus();$('field').scrollIntoView({block:'center'})}
 }
}
async function copy(s){
 try{await navigator.clipboard.writeText(s);say('已复制'+(r.local?' · 链接仅限本机':''))}
 catch{const el=document.createElement('textarea');el.value=s;document.body.append(el);el.select();let ok=document.execCommand('copy');el.remove();say(ok?'已复制':'请选择文本后手动复制',!ok)}
}
function download(){
 const lines=[['记录范围','主题','品类','轮次','来源','选款','留言','时间',...labels],...r.summary.rows.map(row=>[stamp(r),r.theme,r.productLabel,r.seq,row.source==='friends'?(r.local?'现场试投':'投票页'):(r.demo?'小红书模拟':'小红书手工录入'),row.choice,row.note,row.created||r.snapshots[0]?.time]),
 ...r.snapshots.map(s=>[stamp(r),r.theme,r.productLabel,r.seq,r.demo?'模拟 '+timeLabel(s):'小红书快照','','',s.time,...keys.map(k=>s[k])])];
 const cell=z=>{let v=String(z??'');if(/^\s*[=+\-@]/.test(v))v="'"+v;return '"'+v.replaceAll('"','""')+'"'};
 const blob=new Blob(['\ufeff'+lines.map(row=>row.map(cell).join(',')).join('\r\n')],{type:'text/csv;charset=utf-8'});
 const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download=r.theme+'_'+r.productLabel+'_V'+r.seq+'_'+stamp(r)+'.csv';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),4000)
}
function leave(){return !dirty||confirm('小红书录入还未保存，确定离开吗？')}
$('tabs').onclick=e=>{let b=e.target.closest('button');if(!b||working||b.dataset.tab===tab||!leave())return;dirty=false;
 const t=b.dataset.tab;if(t==='data'&&r.cloud)run({op:'sync',id:r.id},t,'已同步本轮公网反馈');else if(t==='data'||t==='revise')jump(r.id,t);else view(t)};
$('history').onchange=e=>{if(leave())jump(e.target.value);else hdr()};
$('product').onchange=e=>{
 if(!leave()){hdr();return}
 run({op:'open',product:e.target.value,designId:r.design.designId},tab)
};
$('app').addEventListener('click',async e=>{
 const b=e.target.closest('button');if(!b||working)return;
 const a=b.dataset.act;
 if(!a&&!b.dataset.round&&!b.dataset.phase)return;
 if(!leave())return;
 if(b.dataset.round)return jump(b.dataset.round);
 if(a==='simulate'||b.dataset.phase){
  if(!r.demo)sessionStorage.setItem('return22',r.id);
  return run({op:'simulate',id:r.id,phase:Number(b.dataset.phase||3)},'data','仅生成本地演练数据，未向平台发帖')
 }
 if(a==='record'){
  if(r.demo){say('演练区与真实数据分离，请先回到正式记录');return}
  if(r.closed){say('本轮已经结束');return}
  view('data');$('inputBox').open=true;$('inputBox').querySelector('input').focus();return
 }
 if(a==='again')return run({op:'simulate',id:r.id,fresh:true},'data','已新建独立演练，旧版记录仍可查看');
 if(a==='exit'){
  const next=historyItems.find(t=>t.id===sessionStorage.getItem('return22')&&!t.demo)||historyItems.find(t=>!t.demo&&t.theme===r.theme&&t.product===r.product)||historyItems.find(t=>!t.demo);
  if(next)return jump(next.id,'data');location.href='/';return
 }
 if(a==='copy'){
  const link=$('address').value;
  const content=$('moments').value;
  copy((r.local?'【本机草稿 · 请勿转发】\n':'')+content+(content.includes(link)?'':'\n'+link));return
 }
 if(a==='qr'){
  const image=new Image(),canvas=document.createElement('canvas');canvas.width=canvas.height=984;
  image.onload=()=>{const context=canvas.getContext('2d');context.imageSmoothingEnabled=false;context.drawImage(image,0,0,984,984);
   const save=document.createElement('a');save.download=r.theme+'_'+r.productLabel+'_V'+r.seq+'_投票二维码.png';save.href=canvas.toDataURL('image/png');save.click()};
  image.onerror=()=>say('未生成二维码，请先复制投票链接',true);
  image.src='data:image/svg+xml;charset=utf-8,'+encodeURIComponent(r.shareQR.replace('<svg ','<svg width="984" height="984" '));return
 }
 if(a==='lanOn'||a==='lanOff')return lan(a);
 if(a==='link')return copy($('address').value);
 if(a==='toggle'&&r.cloud&&!confirm(r.closed?'确定重新开放本轮公网投票吗？':'确定结束本轮公网投票吗？原留言与记录保留。'))return;
 if(a==='toggle')return run({op:'toggle',id:r.id,closed:!r.closed},'friends');
 if(a==='publish'&&confirm('确认将本轮三张成品预览、主题与尺寸发布到 saig.lantian.online？此前的本机试投不会进入公网统计。不会代发朋友圈。'))return run({op:'publish',id:r.id,confirmed:true},'friends','投票页已发布，请核对文案和网址');
 if(a==='sync'||(a==='refresh'||a==='board')&&r.cloud)return run({op:'sync',id:r.id},a==='sync'?tab:'data','已同步本轮公网反馈');
 if(a==='refresh'||a==='board')return jump(r.id,'data');
 if(a==='revise')return jump(r.id,'revise');
 if(a==='friends')return jump(r.id,'friends');
 if(a==='export')return download();
 if(a==='next')return run({op:'next',id:r.id,field:$('field').value,value:$('value').value,why:$('why').value,suggested:b.dataset.proof==='1'},'revise','新版本已保存，下一轮从零开始')
});
window.addEventListener('focus',()=>{if(r&&tab==='data'&&!working&&!dirty&&!$('inputBox')?.open)jump(r.id,'data')});
async function start(){
 const p=new URLSearchParams(location.search);
 if(p.has('round'))return jump(p.get('round'),hash());
 if(!p.has('design')){
  const {items}=await api({op:'list'});
  if(items.length)return jump(items[0].id,hash());
  location.replace('/');return;
 }
 return run({op:'open',designId:p.get('design'),product:'magnet'},hash())
}
start().catch(e=>$('init').textContent=e.message)
})();
