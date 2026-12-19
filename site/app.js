'use strict';
const $ = id => document.getElementById(id);
const all = (selector,root=document) => Array.from(root.querySelectorAll(selector));
const icon = name => '<svg aria-hidden="true"><use href="#'+name+'"/></svg>';
const esc = str => String(str).replace(/[&<>"']/g,x=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[x]));
const keys = ['width','height','bleed','safe'];
const state = {design:null,status:null,view:'mock',detail:'guides',code:'A1',working:false,dirty:false};
const find = code => state.design.items.find(x=>x.id===code);
let dismiss;
function toast(msg,err=false){
  clearTimeout(dismiss);
  const el=$('toast');
  const top=$('sources').open?$('sources'):$('proof').open?$('proof'):document.body;
  top.append(el);
  el.textContent=msg;
  el.className='toast'+(err?' err':'');
  el.hidden=false;
  dismiss=setTimeout(()=>{el.hidden=true},err?6400:3300);
}
async function api(endpoint,data,raw=false){
  let res;
  try{
    res=await fetch('/api/'+endpoint,data?{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)}:{});
  }catch(e){throw new Error('无法连接本机服务，请重新打开启动入口')}
  if(!res.ok) throw new Error((await res.json()).error||'操作失败，请重试');
  return raw?res:res.json();
}
function busy(on,ai=false){
  state.working=on;
  document.body.classList.toggle('busy',on);
  $('generator').setAttribute('aria-busy',on);
  $('theme').readOnly=on;
  $('model').querySelector('span').textContent=on&&ai?'正在提炼主题…':'用赛事 AI 提炼主题';
  $('build').disabled=on;
  $('model').disabled=on||!state.status?.configured;
  $('change').disabled=on;
  $('voices').disabled=on||!state.design?.allowed;
  $('reset').disabled=on;
}
async function design(data){
  if(state.working) return false;
  busy(true,data.useAI);
  try{
    state.design=await api('design',data);
    $('theme').value=state.design.theme;
    refresh();
    return true;
  }catch(e){
    toast(e.message,true);
    return false;
  }finally{busy(false)}
}
function redraw(values){
  return design({designId:state.design.designId,...values});
}
async function switchTheme(name,ai=false){
  if(!state.design) return;
  const selected=String(name||'').trim();
  if(!selected){$('theme').focus();return toast('请输入一个公开的街区主题',true)}
  if(await design({theme:selected,useAI:ai,sizes:state.design.sizes,unverified:state.design.unverified})){
    const d=state.design;
    toast(d.mode==='fallback'?d.message:'已生成「'+d.theme+'」九款图案'+(d.allowed?'':'，附加素材待核'),d.mode==='fallback');
  }
}
function pressed(id,attr,value){
  all('button',$ (id)).forEach(b=>b.setAttribute('aria-pressed',String(b.dataset[attr]===value)));
}
function fit(node){
  const box=node.querySelector('.object');
  if(!box || !node.clientWidth||!node.clientHeight)return;
  const s=find(node.dataset.code).size;
  const {width:w,height:h,bleed:b,safe:g}=s;
  const mode=node.dataset.mode;
  const crop=['mock','actual'].includes(mode);
  const bag=mode==='mock'&&box.classList.contains('bag');
  const mag=mode==='mock'&&box.classList.contains('magnet');
  const artW=crop?w:w+2*b,artH=crop?h:h+2*b;
  const frac=mode==='mock'?(bag?.618:mag?.67:.754):.865;
  let factor=Math.min((node.clientWidth*(bag?.71:mag?.72:.85))/artW,node.clientHeight*frac/artH);
  if(mode==='actual')factor=96/25.4*Number($('scale').value)/100;
  const values={w:artW*factor+'px',h:artH*factor+'px',
    strap:artH*factor*.38+'px',handle:artW*factor*.105+'px',
    imgw:(100+200*b/w)+'%',imgh:(100+200*b/h)+'%',left:(-100*b/w)+'%',top:(-100*b/h)+'%',
    cutx:(100*b/artW)+'%',cuty:(100*b/artH)+'%',safex:(100*(b+g)/artW)+'%',safey:(100*(b+g)/artH)+'%'};
  for(const [key,val] of Object.entries(values))box.style.setProperty('--'+key,val);
}
const resize=new ResizeObserver(entries=>entries.forEach(e=>{if(e.target.isConnected)fit(e.target)}));
function mount(root,html){
  all('.stage',root).forEach(x=>resize.unobserve(x));
  root.innerHTML=html;
  all('.stage',root).forEach(x=>{fit(x);resize.observe(x)});
}
function stage(it,mode){
  if(!state.design.allowed)return '<div class="stage locked">来源待核 · 暂停预览</div>';
  return '<div class="stage '+mode+'" data-code="'+it.id+'" data-mode="'+mode+'">'+
    '<div class="object '+it.product+(['mock','actual'].includes(mode)?' cropped':'')+'">'+
    (mode==='mock'&&it.product==='bag'?'<i class="stitch"></i>':'')+
    '<div class="flat"><img alt="'+it.series+' · '+it.productName+'" src="'+it.preview+'"></div>'+
    (mode==='guides'?'<i class="cut"></i><i class="safety"></i>':'')+'</div></div>';
}
function grid(){
  const d=state.design;
  pressed('viewMode','view',state.view);
  $('hint').textContent=state.view==='mock'?'点击作品看大图、改规格、导出单件':state.view==='art'?'平面稿含出血，点击查看单件尺寸':'红实线为成品框，蓝虚线内为文字安全区';
  mount($('galleryGrid'),d.items.map(it=>
    '<button class="work" data-code="'+it.id+'" aria-label="'+it.id+' '+it.series+' '+it.productName+'"'+(d.allowed?'':' disabled')+'>'+
     stage(it,state.view)+'<span class="caption"><b>'+it.id+'</b><em>'+it.series+'</em><small>'+it.productName+'</small>'+icon('expand')+'</span></button>'
  ).join(''));
}
function refresh(){
  const d=state.design,p=d.plan;
  $('source').disabled=false;
  $('bundle').disabled=!d.allowed;
  $('voices').disabled=!d.allowed;
  $('title').textContent=d.theme;
  $('colors').innerHTML=d.items[0].palette.slice(0,6).map(c=>'<i title="'+c+'" style="--swatch:'+c+'"></i>').join('');
  $('colorName').textContent=p.palette+' · '+p.light;
  $('concept').innerHTML=[p.art,p.tile+'纹 · 横排约 '+p.rhythm+' 砖',p.badge+'与绶带'].map((item,n)=>
    '<p><b>'+'ABC'[n]+'</b><strong>'+d.items[n*3].series+'</strong><span>'+esc(item)+'</span></p>').join('');
  $('mode').textContent=d.message+(d.variant?' · 已换色':'');
  $('mode').dataset.state=d.mode;
  $('custom').hidden=d.printedTheme===d.theme;
  $('custom').textContent='自定义主题参与图案选择。手绘字库暂用「'+d.printedTheme+'」题签，完整主题保留在文件名和来源表';
  $('pending').hidden=d.allowed;
  $('pending').querySelector('p').textContent='附加素材「'+d.unverified+'」没有来源证明。已暂停预览、印稿与打样包导出';
  $('sizeList').innerHTML=d.items.slice(0,3).map((it,i)=>{
    const s=it.size;
    return '<button data-code="'+it.id+'"'+(d.allowed?'':' disabled')+'><b>'+it.productName+'</b><span>'+s.width+' × '+s.height+'</span><small>出血 '+s.bleed+'</small>'+icon('edit')+'</button>';
  }).join('');
  pressed('themes','theme',d.theme);
  grid();
}
function displayCanvas(){
  const it=find(state.code),s=it.size;
  const view=state.detail;
  pressed('detailMode','view',view);
  mount($('canvas'),stage(it,view));
  $('legend').innerHTML={
    mock:'样机示意 · 承印图案已按成品框裁切',
    art:'平面稿含出血 · '+it.widthWithBleed+' × '+it.heightWithBleed+' mm',
    guides:'<b class="pink">成品框 '+s.width+' × '+s.height+'</b><b class="blue">安全距离 '+s.safe+' mm</b><span>外延出血 '+s.bleed+' mm</span>',
    actual:'按成品框显示，需先用直尺校准屏幕。印刷选择实际大小或 100%'
  }[view];
  $('calibrate').hidden=view!=='actual';
  $('ruler').style.width=(50*96/25.4*Number($('scale').value)/100)+'px';
}
function setNumbers(values){
  keys.forEach(key=>{$(key).value=values[key]});
  checkNumbers();
}
function checkNumbers(){
  const it=find(state.code);
  const values=Object.fromEntries(keys.map(k=>[k,Number($(k).value)]));
  const {width,height,bleed,safe}=values;
  state.dirty=keys.some(k=>it.size[k]!==values[k]);
  $('apply').disabled=!state.dirty;
  $('pdf').disabled=$('svg').disabled=state.dirty||!state.design.allowed;
  $('resizeIssue').textContent=state.dirty?'参数尚未应用，当前预览保留原稿':'';
  const valid=keys.every(k=>Number.isFinite(values[k])&&values[k]>0);
  $('physical').textContent=valid?'含出血 '+ +(width+bleed*2).toFixed(1)+' × '+ +(height+bleed*2).toFixed(1)+' mm':'请填写有效的正数';
  return values;
}
function openProof(code,view='guides'){
  if(state.working||!state.design?.allowed)return;
  state.code=code;
  state.detail=view;
  const d=state.design,it=find(code);
  $('proofId').textContent=code+'　/　'+d.theme+'　·　'+it.series;
  $('proofTitle').textContent=it.productName+(it.product==='bag'?' · 正面印区':' · 成品');
  $('proof').querySelector('.spec h3').textContent=it.product==='bag'?'印区规格':'成品规格';
  $('process').textContent=it.process;
  $('itemSource').textContent=it.material;
  $('itemInfo').textContent='AI 生成 · '+d.plan.palette+' · 手绘路径。建筑元素只作装饰，不对应实景';
  $('alternates').innerHTML=d.items.filter(m=>m.product===it.product).map(m=>
    '<button data-code="'+m.id+'" aria-pressed="'+(m.id===code)+'">'+m.id+' '+m.series+'</button>').join('');
  if(!$('proof').open){$('proof').showModal();$('proof').scrollTop=0}
  setNumbers(it.size);
  displayCanvas();
}
async function applySize(e){
  e.preventDefault();
  if(!state.dirty||state.working)return;
  const item=find(state.code),sizes={[item.product]:checkNumbers()};
  $('apply').disabled=true;
  if(await redraw({sizes})){
    openProof(state.code,'guides');
    $('proof').scrollTop=0;
    toast(item.productName+'的三款图案均已重排');
  }else{
    $('apply').disabled=false;
    $('resizeIssue').textContent='参数未通过检查，查看错误提示后再调整';
  }
}
function openSources(code=null){
  const d=state.design,p=d.plan;
  if(!d)return;
  $('sourcePlan').textContent='「'+d.theme+'」 · '+d.message+' · '+d.plannedAt.slice(0,19).replace('T',' ')+' 北京时间';
  $('sourceDetails').textContent=p.art+' / '+p.palette+' / '+p.light+' / '+p.tile+'纹 / '+p.badge+' / 帆布袋横排参考 '+p.rhythm+' 砖。'+
    (d.variant?'初始配色为'+d.requested.palette+'，本机已换色。':'')+
    '图面题字「'+d.printedTheme+'」。自绘图形和字形路径，无外部照片、图案或字体文件。街区元素不代表建筑复原';
  $('originList').innerHTML=d.items.map(it=>
    '<details '+(code===it.id?'open':'')+'><summary><b>'+it.id+'　'+it.series+' · '+it.productName+'</b><span>'+esc(it.material)+'</span></summary>'+
      '<p>'+esc(it.material)+' · AI 生成 · 本工具自绘路径</p><p class="fine">'+esc(it.source)+'</p>'+
      '<p class="fine">成品或印区 '+it.size.width+' × '+it.size.height+' mm，单边出血 '+it.size.bleed+' mm，安全距离 '+it.size.safe+' mm</p>'+
      '<p class="fine">'+esc(it.file)+' · PDF / SVG</p></details>').join('');
  $('attach').open=!d.allowed;
  $('extra').disabled=!d.allowed;
  $('extra').value=d.unverified||'来源待核的街景照片';
  $('register').textContent=d.allowed?'登记并暂停导出':'移除待核素材';
  $('sourceIssue').textContent=d.allowed?'':'此项没有使用依据。已暂停印刷文件与整包导出';
  if(!$('sources').open){$('sources').showModal();$('sources').scrollTop=0}
  if(code) $('originList').querySelector('details[open]')?.scrollIntoView({block:'center'});
}
async function pending(name=''){
  if(state.working)return;
  if(await redraw({unverified:name})){
    $('sources').close();
    $('proof').close();
    toast(state.design.allowed?'已恢复内置图案和导出':'来源待核，已暂停印稿与整包导出',!state.design.allowed);
  }
}
async function download(format,item){
  if(state.working)return;
  if(!state.design.allowed&&format!=='csv')return toast('附加来源待核，无法导出',true);
  if(state.dirty&&item)return toast('先应用参数后再下载',true);
  const source=$(format==='zip'?'bundle':format);
  source.disabled=true;
  try{
    const d=state.design;
    const res=await api('export',{designId:d.designId,format,item},true);
    const blob=await res.blob();
    const match=/filename\*=UTF-8''(.+)/i.exec(res.headers.get('content-disposition')||'');
    const filename=match?decodeURIComponent(match[1]):'江岸印象.'+format;
    const a=document.createElement('a');
    a.href=URL.createObjectURL(blob);
    a.download=filename;
    document.body.append(a);a.click();a.remove();
    setTimeout(()=>URL.revokeObjectURL(a.href),15000);
    toast('已生成 '+filename+'，请查看浏览器下载');
  }catch(e){toast(e.message,true)}
  finally{source.disabled=format!=='csv'&&!state.design.allowed}
}
function clickIn(id,attr,callback){
  $(id).addEventListener('click',e=>{
    const el=e.target.closest('button[data-'+attr+']');
    if(el&&!el.disabled)callback(el.dataset[attr]);
  });
}
$('generator').onsubmit=e=>{e.preventDefault();switchTheme($('theme').value)};
$('model').onclick=()=>switchTheme($('theme').value,true);
$('change').onclick=async()=>{if(state.design&&await redraw({variant:(state.design.variant+1)%4}))toast('已更换配色，图案和尺寸保留')};
$('reset').onclick=async()=>{
  if(await design({theme:'黎黄陂路'})){
    state.view='mock';grid();toast('已恢复黎黄陂路和默认规格');
  }
};
clickIn('themes','theme',x=>switchTheme(x));
clickIn('viewMode','view',x=>{state.view=x;grid()});
clickIn('detailMode','view',x=>{state.detail=x;displayCanvas()});
clickIn('galleryGrid','code',x=>openProof(x,state.view==='mock'?'art':state.view));
clickIn('sizeList','code',x=>openProof(x));
clickIn('alternates','code',x=>{
  if(state.dirty)return toast('请先应用参数，或关闭后重新打开',true);
  openProof(x,state.detail);
});
$('resizer').oninput=checkNumbers;
$('resizer').onsubmit=applySize;
$('defaultSize').onclick=()=>setNumbers(state.status.sizes[find(state.code).product]);
$('scale').oninput=()=>{const stageEl=$('canvas').querySelector('.stage');if(stageEl)fit(stageEl);$('ruler').style.width=(50*96/25.4*Number($('scale').value)/100)+'px'};
$('source').onclick=$('showPlan').onclick=()=>openSources();
$('origins').onclick=()=>openSources(state.code);
$('register').onclick=()=>{
  const name=$('extra').value.trim();
  if(state.design.allowed&&!name){$('sourceIssue').textContent='请填写附加素材名称';return}
  pending(state.design.allowed?name:'');
};
$('removeTop').onclick=()=>pending('');
$('voices').onclick=()=>{
  if(!state.design?.allowed||state.working)return;
  const row=new URLSearchParams(location.search).get('resume');
  const dest=row&&state.design.designId===state.resumeDesign?'/studio?round='+encodeURIComponent(row):'/studio?design='+state.design.designId;
  location.assign(dest);
};
$('bundle').onclick=()=>download('zip');
$('csv').onclick=()=>download('csv');
$('pdf').onclick=()=>download('pdf',state.code);
$('svg').onclick=()=>download('svg',state.code);
all('.close').forEach(b=>b.onclick=()=>b.closest('dialog').close());
all('dialog').forEach(d=>d.addEventListener('close',()=>{if(d.contains($('toast'))){$('toast').hidden=true;document.body.append($('toast'))}}));
async function start(){
  try{
    state.status=await api('status');
    $('themes').innerHTML=state.status.presets.map(t=>'<button type="button" data-theme="'+esc(t)+'">'+esc(t)+'</button>').join('');
    if(!state.status.configured)$('modelNote').textContent='本机没有可用的赛事配置。可继续使用本地绘制与导出';
    const row=new URLSearchParams(location.search).get('resume');
    if(row){
      try{
        const saved=await api('studio',{op:'get',id:row});
        state.design=saved.design;
        state.resumeDesign=state.design.designId;
        $('theme').value=state.design.theme;
        refresh();
        toast('已载入'+(saved.demo?'模拟演练 · ':'')+'第 '+saved.seq+' 版，可下载九款打样');
        return;
      }catch(e){toast(e.message,true)}
    }
    await design({theme:'黎黄陂路'});
  }catch(e){
    $('mode').textContent=e.message;
    $('mode').dataset.state='fallback';
    toast(e.message,true);
  }
}
start();
