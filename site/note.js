/* Jiang'an Impressions. Browser-only artwork and editable copy for a 3:4 note. */
(() => {
  'use strict';
  const live = new WeakMap();
  const W=1080, H=1440;
  const chinese='"PingFang SC","Microsoft YaHei","Noto Sans CJK SC",sans-serif';
  const display='"Songti SC","STSong","Noto Serif CJK SC",serif';
  const latin='Arial,sans-serif';
  const names={card:'明信片',bag:'帆布袋',magnet:'冰箱贴'};
  const ids={card:'1',bag:'2',magnet:'3'};
  const shades={
    card: ['#eed5ae','#dbc099','#ad3a25','#372e29','#fff6de'],
    magnet:['#d2e2d6','#a0b8ab','#b33825','#193c33','#fff6e3'],
    bag:['#eed3be','#d2ac92','#923125','#332c2b','#fff5e2']
  };
  const enc=new TextEncoder();
  const tick=()=>new Promise(resolve=>setTimeout(resolve,0));
  const guard=(v,min,max)=>Math.min(max,Math.max(min,v));
  const short=(s,n)=>Array.from(String(s||'')).slice(0,n).join('');
  function random(seed){
    let x=seed|0;
    return ()=>{x=(Math.imul(x,1664525)+1013904223)>>>0;return x/4294967296};
  }
  function around(c,x,y,degree,draw){
    c.save();c.translate(x,y);c.rotate(degree*Math.PI/180);draw();c.restore();
  }
  function box(c,x,y,w,h,r=0){
    r=Math.min(Math.max(0,r),w/2,h/2);
    c.beginPath(); c.moveTo(x+r,y);
    c.arcTo(x+w,y,x+w,y+h,r);c.arcTo(x+w,y+h,x,y+h,r);
    c.arcTo(x,y+h,x,y,r);c.arcTo(x,y,x+w,y,r);c.closePath();
  }
  function fill(c,col,x,y,w,h,r=0){box(c,x,y,w,h,r);c.fillStyle=col;c.fill()}
  function line(c,col,width,x1,y1,x2,y2){
    c.strokeStyle=col;c.lineWidth=width;c.beginPath();c.moveTo(x1,y1);c.lineTo(x2,y2);c.stroke();
  }
  function dot(c,x,y,r,col){c.fillStyle=col;c.beginPath();c.arc(x,y,r,0,Math.PI*2);c.fill()}
  function words(c,text,x,y,size,color,max=950,weight=650,font=chinese,align='center'){
    c.save();c.textAlign=align;c.textBaseline='middle';c.fillStyle=color;
    c.font=weight+' '+size+'px '+font;
    const ratio=Math.min(1,max/Math.max(1,c.measureText(text).width));
    c.font=weight+' '+(size*ratio)+'px '+font;
    c.fillText(text,x,y);c.restore();
  }
  function shadow(c,blur,x,y,alpha=.25){
    c.shadowColor='rgba(38,29,17,'+alpha+')';c.shadowBlur=blur;c.shadowOffsetX=x;c.shadowOffsetY=y;
  }
  function grad(c,x,y,w,h,stops){
    const g=c.createLinearGradient(x,y,x+w,y+h);stops.forEach(([o,color])=>g.addColorStop(o,color));return g;
  }
  function spark(c,x,y,r,color){
    around(c,x,y,10,()=>{
      c.beginPath();c.moveTo(0,-r);
      c.bezierCurveTo(r*.08,-r*.2,r*.2,-r*.08,r,0);
      c.bezierCurveTo(r*.2,r*.08,r*.08,r*.2,0,r);
      c.bezierCurveTo(-r*.08,r*.2,-r*.2,r*.08,-r,0);
      c.bezierCurveTo(-r*.2,-r*.08,-r*.08,-r*.2,0,-r);
      c.fillStyle=color;c.fill();
    });
  }
  function twig(c,x,y,s,degrees,color,opacity){
    around(c,x,y,degrees,()=>{
      c.scale(s,s);c.globalAlpha=opacity;c.strokeStyle=color;c.lineWidth=3;
      c.beginPath();c.moveTo(0,0);c.bezierCurveTo(72,-24,65,-202,174,-287);c.stroke();
      for(const [a,b,turn,scale] of [[35,-37,-70,1.3],[51,-81,45,1.1],[67,-128,-45,1.12],[86,-168,57,1.2],[98,-194,-23,.9],[125,-236,72,.8],[143,-257,11,.88]]){
        around(c,a,b,turn,()=>{
          c.scale(scale,scale);c.beginPath();c.moveTo(0,0);c.bezierCurveTo(-39,-24,-22,-78,4,-104);c.bezierCurveTo(31,-66,27,-25,0,0);c.fillStyle=color;c.fill();
          c.beginPath();c.moveTo(0,0);c.quadraticCurveTo(6,-33,2,-79);c.lineWidth=1.4;c.strokeStyle='#edf3dd';c.stroke();
        });
      }
    });
  }
  function grain(c,seed){
    const rand=random(seed),layer=c.canvas.ownerDocument.createElement('canvas');
    layer.width=layer.height=176;
    const g=layer.getContext('2d'),im=g.createImageData(176,176);
    for(let i=0;i<im.data.length;i+=4){
      const q=rand()>.48?255:35;
      im.data[i]=im.data[i+1]=im.data[i+2]=q;im.data[i+3]=Math.floor(rand()*15);
    }
    g.putImageData(im,0,0);c.fillStyle=c.createPattern(layer,'repeat');c.fillRect(0,0,W,H);
  }
  function pencil(c,x,y,angle,n){
    around(c,x,y,angle,()=>{
      c.scale(n,n);c.save();shadow(c,13,7,12,.26);
      fill(c,'#573d29',-14,-230,28,421,4);c.restore();
      fill(c,'#d0984d',-14,-230,28,420,3);fill(c,'#efb95f',-6,-230,12,420);
      fill(c,'#956238',9,-230,5,420);fill(c,'#397967',-14,-230,28,69,3);
      fill(c,'#d9bb85',-14,-168,28,10);fill(c,'#d9bb85',-14,-153,28,3);
      c.beginPath();c.moveTo(-14,188);c.lineTo(0,243);c.lineTo(14,188);c.fillStyle='#f6d7a2';c.fill();
      c.beginPath();c.moveTo(-4,227);c.lineTo(0,243);c.lineTo(4,227);c.fillStyle='#343126';c.fill();
    });
  }
  function envelope(c,x,y,w,h,angle){
    around(c,x,y,angle,()=>{
      c.save();shadow(c,26,5,13,.16);fill(c,'#d7b387',-w/2,-h/2,w,h,6);c.restore();
      fill(c,'#dcb986',-w/2,-h/2,w,h,6);
      for(const sign of [-1,1])line(c,'#b88b5c',2,sign*w/2,h/2,0,-h*.03);
      c.save();shadow(c,7,0,5,.11);c.beginPath();c.moveTo(-w/2,-h/2);c.lineTo(w/2,-h/2);c.lineTo(0,h*.11);c.closePath();c.fillStyle='#e8c79c';c.fill();c.restore();
    });
  }
  function ground(c,d,p,index,pal){
    const [a,b,red,ink,cream]=pal;
    fill(c,grad(c,0,240,1070,950,[[0,a],[1,b]]),0,0,W,H);
    if(p==='magnet'){
      // A shallow refrigerator door, with its own painted seam and steel trim.
      fill(c,grad(c,0,0,72,0,[[0,'#5d766e60'],[.4,'#ffffff29'],[1,'#ffffff00']]),0,0,72,H);
      fill(c,grad(c,1016,0,64,0,[[0,'#63736c00'],[.75,'#395d5240'],[.96,'#4d625877'],[1,'#f4e7bf70']]),1016,0,64,H);
      line(c,'#39645548',3,1056,0,1056,H);
      around(c,1061,817,0,()=>{
        c.save();shadow(c,12,-5,7,.19);fill(c,'#6a766a',-34,-153,52,308,19);c.restore();
        fill(c,grad(c,-34,0,52,0,[[0,'#8c978d'],[.16,'#e4e7d8'],[.34,'#f4f4e9'],[.8,'#adb5a9'],[1,'#7b887d']]),-34,-161,52,310,18);
      });
      if(index){
        around(c,-19,430,-14,()=>{
          c.save();shadow(c,16,4,7,.18);fill(c,'#fff5d6',-82,-111,204,270,2);c.restore();
          for(let j=0;j<6;j++)line(c,'#6084773b',2,-43,-26+j*29,94,-26+j*29);
          dot(c,41,-78,24,red);dot(c,35,-85,9,'#ffca8f66');
        });
      }
    }else if(p==='card'){
      const rand=random(829);
      for(let i=0;i<85;i++){
        const q=rand()*1500;
        around(c,0,q,-9,()=>line(c,'rgba(112,67,27,'+(rand()*.046)+')',rand()*3+1,0,0,W*1.1,0));
      }
      if(index)envelope(c,496,761,805,552,10);
      else envelope(c,552,1023,545,341,11);
      pencil(c,index?962:907,index?880:1036,24,index?1.24:.96);
    }else{
      for(let j=-H;j<W;j+=14)line(c,'#fff9e713',1.4,j,0,j+H,H);
      for(let j=0;j<W+H;j+=14)line(c,'#58281809',1.6,j,0,j-H,H);
      around(c,1089,956,-12,()=>{
        fill(c,'#ae593c25',-169,-420,310,912,13);
        for(let j=0;j<3;j++)line(c,'#fbe6c983',8,-156+j*14,-420,-156+j*14,490);
      });
    }
    // Window light and foliage are original decorations, outside the print area.
    around(c,532,688,-26,()=>{
      for(let j=0;j<4;j++){
        fill(c,grad(c,0,j*204-393,0,140,[[0,'#fffcee00'],[.17,'#fffcea65'],[.84,'#fffcea38'],[1,'#fffcea00']]),-980,j*204-393,1960,140);
      }
    });
    twig(c,1095,288,1.02,188,ink,.13);
    twig(c,-49,1233,index?.88:.98,-13,ink,p==='card'?.69:.40);
    if(p!=='card')twig(c,1090,1200,.79,-49,ink,.15);
    // Hand-painted editorial title and folio.
    fill(c,grad(c,0,0,0,382,[[0,cream],[.59,cream],[1,cream+'00']]),0,0,W,390);
    line(c,ink,2,67,107,1013,107);
    dot(c,79,67,12,red);
    words(c,'江岸印象',107,67,31,ink,230,720,chinese,'left');
    words(c,'WUHAN  /  JIANG AN',329,68,23,ink,278,600,latin,'left');
    words(c,'第 '+d.round+' 轮   ·   0'+(index+1)+' / 04',1010,68,26,ink,320,600,chinese,'right');
  }
  function art(c,item,img,x,y,w,h,rad=0){
    const {width:pw,height:ph,bleed}=item.size;
    c.save();box(c,x,y,w,h,rad);c.clip();
    // Match the actual TrimBox, independent from SVG natural dimensions.
    const dx=bleed/pw*w,dy=bleed/ph*h;
    c.drawImage(img,x-dx,y-dy,w+2*dx,h+2*dy);c.restore();
  }
  function magnet(c,item,img,w,h){
    const r=Math.min(w,h)*.041;
    c.save();shadow(c,w*.083,w*.023,w*.047,.33);
    fill(c,'#25332f',-w/2,-h/2,w,h,r);c.restore();
    for(let q=10;q>0;q--){
      const off=q*w*.0024;
      fill(c,q>8?'#29342e':q>5?'#4d5b52':'#7a7563',-w/2+off*.38,-h/2+off,w,h,r);
    }
    art(c,item,img,-w/2,-h/2,w,h,r);
    fill(c,grad(c,-w*.5,-h*.5,w*.98,h*.75,[[0,'#ffffff40'],[.23,'#ffffff08'],[.28,'#ffffff19'],[.32,'#ffffff02'],[.82,'#ffffff00'],[1,'#17100b1a']]),-w/2,-h/2,w,h,r);
    box(c,-w/2+1,-h/2+1,w-2,h-2,r);c.strokeStyle='#fffdf291';c.lineWidth=2;c.stroke();
  }
  function postcard(c,item,img,w,h){
    c.save();shadow(c,w*.05,w*.012,w*.032,.33);
    fill(c,'#b89369',-w/2,-h/2,w,h,1);c.restore();
    fill(c,'#b99c79',-w/2+1,-h/2+5,w,h,1);
    fill(c,'#f9f2de',-w/2,-h/2+2.4,w,h,1);
    art(c,item,img,-w/2,-h/2,w,h,1);
    line(c,'#fffdf58c',1.8,-w/2,-h/2,w/2,-h/2);
  }
  function tote(c,item,img,w,h){
    const s=Math.min(w,h),handle=Math.min(.32*h,.43*w),top=-h/2+handle/2;
    const bh=h-handle;
    const ribbon=s*.075;
    function loop(){
      c.beginPath();c.moveTo(-w*.244,top+bh*.064);
      c.bezierCurveTo(-w*.24,top-handle*1.35,w*.24,top-handle*1.35,w*.244,top+bh*.064);
    }
    c.save();shadow(c,s*.047,s*.022,s*.032,.24);loop();c.lineWidth=ribbon;c.strokeStyle='#dac6a3';c.stroke();c.restore();
    loop();c.lineWidth=ribbon;c.strokeStyle=grad(c,-w*.25,0,w*.5,0,[[0,'#cab48e'],[.35,'#fff4d6'],[.75,'#ecdabd'],[1,'#c8ac83']]);c.stroke();
    loop();c.lineWidth=s*.0038;c.setLineDash([s*.009,s*.008]);c.strokeStyle='#ac8f615e';c.stroke();c.setLineDash([]);
    c.save();shadow(c,w*.06,w*.017,w*.038,.32);
    fill(c,'#c4ac84',-w/2,top,w,bh,s*.028);c.restore();
    fill(c,grad(c,-w/2,top,w,bh*.7,[[0,'#f7e9cf'],[.44,'#e0cfaf'],[.78,'#f8ecce'],[1,'#dfccaa']]),-w/2,top,w,bh,s*.027);
    const ratio=item.size.width/item.size.height;
    const aw=Math.min(w*.865,bh*.805*ratio),ah=aw/ratio;
    art(c,item,img,-aw/2,top+bh*.537-ah/2,aw,ah);
    c.save();box(c,-w/2,top,w,bh,s*.026);c.clip();
    for(let j=0;j<w;j+=2.6)line(c,'#5c451309',1,-w/2+j,top,-w/2+j,top+bh);
    for(let j=0;j<bh;j+=2.4)line(c,'#ffe5af18',.92,-w/2,top+j,w/2,top+j);
    fill(c,grad(c,-w/2,top,w,bh*.09,[[0,'#674b2824'],[.08,'#fff6df17'],[.18,'#744c242b'],[.27,'#fff6df09'],[.72,'#fff5df20'],[.92,'#68471f29'],[1,'#fff6df09']]),-w/2,top,w,bh);c.restore();
    c.setLineDash([s*.008,s*.006]);c.strokeStyle='#805b3588';c.lineWidth=Math.max(1,s*.0022);
    box(c,-w*.48,top+bh*.041,w*.96,bh*.925,s*.019);c.stroke();
    line(c,'#805b3566',1,-w*.48,top+bh*.093,w*.48,top+bh*.093);c.setLineDash([]);
    for(const sign of [-1,1]){
      const x=w*.244*sign;
      fill(c,'#ebd9b8',x-ribbon/2,top,ribbon,bh*.11,2);
      line(c,'#8b79594d',1,x-ribbon/2,top+2,x+ribbon/2,top+bh*.108);
      line(c,'#8b79594d',1,x+ribbon/2,top+2,x-ribbon/2,top+bh*.108);
    }
  }
  function object(c,product,item,img,cx,cy,maxW,maxH,angle){
    const ratio=product==='bag'?guard(item.size.width/item.size.height*.78,.58,.95):item.size.width/item.size.height;
    const w=Math.min(maxW,maxH*ratio),h=w/ratio;
    around(c,cx,cy,angle,()=>({magnet,card:postcard,bag:tote}[product])(c,item,img,w,h));
  }
  function tag(c,x,y,i,text,pal){
    const [a,b,red,ink,cream]=pal;
    around(c,x,y,0,()=>{
      fill(c,cream,-132,-31,264,62,31);
      dot(c,-97,0,25,red);
      words(c,'ABC'[i],-97,1,29,cream,36,750,latin);
      words(c,text,23,0,33,ink,177,650);
    });
  }
  function topic(d){
    const p=d.plan;
    return [p.art||'街角光影',(p.tile||'花砖')+'纹',(p.badge||'旅行')+'纪念章'];
  }
  function paint(c,d,imgs,index){
    const p=d.product,pal=shades[p],item=d.items[Math.max(0,index-1)];
    const [a,b,red,ink,cream]=pal,label=names[p],theme=d.theme;
    const lead={magnet:'贴上冰箱',bag:'背在肩上',card:'寄给你'}[p];
    const ask={magnet:'贴上冰箱，你想每天看见哪一款？',card:'要寄给朋友，你会挑哪一张？',bag:'明天出门，你会背哪一只？'}[p];
    const feature=topic(d);
    const question=[
      '这处街角，最先让你注意到什么？',
      '这组花纹，你想让它更疏还是更密？',
      '纪念章上，你想留下哪一个细节？'
    ][index-1];
    ground(c,d,p,index,pal);
    if(!index){
      const title='把'+theme+lead;
      words(c,title,540,193,93,ink,966,820,display);
      words(c,'三款'+label+'设计，想听听你的选择',540,288,38,red,937,650);
      const configs=p==='bag'
        ?[[287,582,355,372,-6],[787,582,355,372,6],[535,1022,355,368,-3]]
        :p==='card'
        ?[[278,529,437,348,-7],[795,529,433,345,6],[536,970,520,367,-5]]
        :[[286,531,389,351,-7],[783,531,389,351,7],[542,975,425,360,-5]];
      for(let i=0;i<3;i++)object(c,p,d.items[i],imgs[i],...configs[i]);
      tag(c,267,763,0,d.items[0].series,pal);
      tag(c,809,763,1,d.items[1].series,pal);
      tag(c,539,1211,2,d.items[2].series,pal);
      spark(c,515,474,23,cream);spark(c,560,523,12,red);
      spark(c,824,1062,31,cream);spark(c,875,1010,13,red);
    }else{
      const num='ABC'[index-1];
      dot(c,116,199,48,red);words(c,num,116,202,61,cream,72,780,latin);
      words(c,item.series,190,202,82,ink,575,830,display,'left');
      words(c,label,1003,204,36,ink,222,650,chinese,'right');
      words(c,theme+'  ·  '+feature[index-1],70,296,39,red,935,620,chinese,'left');
      const sizes={magnet:[784,681],card:[813,684],bag:[690,757]}[p];
      object(c,p,item,imgs[index-1],538,p==='bag'?851:744,...sizes,index===2?5:-5);
      spark(c,898,417,32,cream);spark(c,942,373,15,red);
      const dim=(p==='bag'?'印区':'成品')+'  '+item.size.width+' × '+item.size.height+' mm';
      fill(c,cream,302,1168,476,69,36);
      words(c,item.id+'   /   '+dim,540,1201,33,ink,435,640);
    }
    fill(c,ink,0,1272,1080,168);
    words(c,index?question:ask,540,1334,47,cream,966,700);
    words(c,'AI 生成   ·   文创设计效果示意',540,1398,26,cream,940,480);
    grain(c,771+index*337);
  }

  function variants(d){
    const [aa,bb,cc]=topic(d),p=d.product,theme=d.theme;
    const size=d.items[0].size,label=names[p],scale=(p==='bag'?'正面印区':'成品尺寸')+' '+size.width+' × '+size.height+' mm';
    const name=theme.length>7?'这条街':theme;
    const intro={
      magnet:'打开冰箱拿一瓶水，也能想起那天逛过的街。如果只能给冰箱留一个位置，我想看看你会选哪款。',
      card:'在旅途中给朋友写一张明信片，你会挑一处街景、一片花纹，还是一枚纪念章？',
      bag:'逛完一条街，把记忆装进每天都能背出门的布袋里。三只袋子摆在一起，你会先拿起哪只？'
    }[p];
    const line={
      magnet:'把'+name+'贴上冰箱，你选哪款？',
      card:'想把'+name+'寄给你，挑哪张？',
      bag:'把'+name+'背出门，哪只更好搭？'
    }[p];
    const q={magnet:'贴上冰箱后，哪处小细节还想放大一点？',card:'写给朋友的话，你想留在哪里？',bag:'换成平时穿的衣服，哪种颜色更容易搭？'}[p];
    const tags='#武汉 #江岸 #'+theme.replace(/\s+/g,'')+' #城市文创 #'+label+' #文创设计';
    const common='三款都以「'+theme+'」为主题，'+scale+'。';
    const custom=d.printedTheme&&d.printedTheme!==theme?'图面统一使用「'+d.printedTheme+'」题签。':'';
    const prompt='你会带走 A、B 还是 C？最打动你的是颜色、图案，还是别的细节？';
    return [
      {title:line,body:intro+'\n\n'+common+custom+'\n\nA｜'+aa+'，像慢慢走过一个街角。\nB｜把'+bb+'连成一片，留住老街的节奏。\nC｜用一枚'+cc+'，给这次散步收个尾。\n\n'+prompt,tags},
      {title:'同一个主题，三种'+label+'画法',body:'把「'+theme+'」画进一件'+label+'，你觉得哪种画法更耐看？\n\nA 街角线描。用'+aa+'组织画面，想留住走过街角时的第一眼。\nB 老街花砖。让'+bb+'重复排列，看看图案的疏密是否合适。\nC 旅行纪念章。把'+cc+'和地名收进一道边框里。\n\n'+scale+'。'+custom+q+' 也欢迎说说你最想改的一处。',tags}
    ];
  }
  const notice='AI 生成 · 原创矢量设计效果示意。街区意象未复原真实建筑。';
  const crcTable=Uint32Array.from({length:256},(_,q)=>{
    let value=q;
    for(let n=0;n<8;n++)value=(value>>>1)^((value&1)?0xedb88320:0);
    return value>>>0;
  });
  function crc(bytes){
    let value=0xffffffff;
    for(const x of bytes)value=(value>>>8)^crcTable[(value^x)&255];
    return (value^0xffffffff)>>>0;
  }
  function record(size){
    const bytes=new Uint8Array(size),v=new DataView(bytes.buffer);
    return {bytes,short:(a,b)=>v.setUint16(a,b,true),long:(a,b)=>v.setUint32(a,b,true)};
  }
  // UTF-8, stored ZIP. The four PNGs already contain compressed data.
  async function archive(entries,active){
    const now=new Date();
    const clock=now.getHours()*2048+now.getMinutes()*32+(now.getSeconds()>>1);
    const date=(Math.max(1980,now.getFullYear())-1980)*512+(now.getMonth()+1)*32+now.getDate();
    const blocks=[],central=[];
    let offset=0,sectionSize=0;
    for(const [path,value] of entries){
      const name=enc.encode(path);
      const bytes=typeof value==='string'?enc.encode('\ufeff'+value):new Uint8Array(await value.arrayBuffer());
      if(!active())return;
      const checksum=crc(bytes),local=record(30),directory=record(46);
      local.long(0,0x04034b50);local.short(4,20);local.short(6,0x0800);
      local.short(10,clock);local.short(12,date);local.long(14,checksum);
      local.long(18,bytes.length);local.long(22,bytes.length);local.short(26,name.length);
      directory.long(0,0x02014b50);directory.short(4,20);
      directory.bytes.set(local.bytes.subarray(4),6);
      directory.long(42,offset);
      blocks.push(local.bytes,name,bytes);central.push(directory.bytes,name);
      sectionSize+=directory.bytes.length+name.length;offset+=local.bytes.length+name.length+bytes.length;
      await tick();
    }
    const end=record(22);end.long(0,0x06054b50);end.short(8,entries.length);end.short(10,entries.length);
    end.long(12,sectionSize);end.long(16,offset);
    return new Blob([...blocks,...central,end.bytes],{type:'application/zip'});
  }
  async function loadItem(item,signal){
    const url=new URL(item.preview,location.href);
    if(url.origin!==location.origin||!/^https?:$/.test(url.protocol))throw new Error('请使用本机图案');
    const res=await fetch(url.href,{signal,credentials:'omit',cache:'no-store',mode:'same-origin',redirect:'error'});
    if(!res.ok)throw new Error('当前图案已不可用，请重新生成九款');
    const xml=await res.text();
    if(xml.length>1600000)throw new Error('图案超出试样尺寸，请重新生成');
    const doc=new DOMParser().parseFromString(xml,'image/svg+xml'),svg=doc.documentElement;
    if(svg.localName!=='svg'||svg.querySelector('parsererror,script,foreignObject,image,style')||
       Array.from(svg.querySelectorAll('*')).some(e=>Array.from(e.attributes).some(a=>a.localName==='href'&&!a.value.startsWith('#')))){
      throw new Error('原始图案格式无效，请重新生成九款');
    }
    const ratio=(item.size.width+2*item.size.bleed)/(item.size.height+2*item.size.bleed);
    svg.setAttribute('width',String(Math.round(Math.min(1,ratio)*1540)));
    svg.setAttribute('height',String(Math.round(Math.min(1,1/ratio)*1540)));
    const source=URL.createObjectURL(new Blob([new XMLSerializer().serializeToString(svg)],{type:'image/svg+xml'}));
    try{
      const img=new Image();
      img.src=source;
      await img.decode();return img;
    }finally{URL.revokeObjectURL(source)}
  }
  function getInput(input){
    const {design,product,round}=input||{};
    if(!design||!design.allowed||design.unverified)throw new Error('附加素材来源待核，暂时无法生成分享图片');
    if(!Object.hasOwn(names,product)||!Array.isArray(design.items))throw new Error('请先选择一种产品');
    const items=Array.from('ABC',key=>design.items.find(i=>i.product===product&&i.id===key+ids[product]));
    if(items.some(i=>!i||!i.preview||!i.size||!Number.isFinite(i.size.width)||!Number.isFinite(i.size.height)||!Number.isFinite(i.size.bleed))){
      throw new Error('需要 A、B、C 三款完整图案，请重新生成');
    }
    return {items,product,theme:short(design.theme,16),printedTheme:short(design.printedTheme,16),plan:design.plan||{},
      round:Number.isInteger(round)&&round>0?round:1,createdAt:design.createdAt||'',mode:design.message||'',version:design.version||''};
  }
  function mount(root,input){
    if(!root?.replaceChildren)throw new Error('Note22 needs a root element');
    live.get(root)?.destroy();
    const doc=root.ownerDocument;
    const shell=doc.createElement('section');
    shell.className='n22-shell';
    shell.setAttribute('aria-label','小红书图文素材');
    root.replaceChildren(shell);
    const find=x=>shell.querySelector('[data-n22="'+x+'"]');
    const uiKeys=['title','body','tags'];
    let d,notes,selected=0,angle=0,run=0,ready=false,controller,phase='idle',assets=[];
    const handle={destroy,ready:Promise.resolve(false)};
    live.set(root,handle);
    try{d=getInput(input)}catch(e){
      shell.textContent=e.message;shell.classList.add('n22-error');return handle;
    }
    notes=variants(d);
    const fileNames=['01_三款同框.png',...d.items.map((it,j)=>'0'+(j+2)+'_'+it.id+'_'+it.series+'.png')];
    const prefix=d.theme+'_'+names[d.product]+'_第'+d.round+'轮';
    shell.innerHTML=
      '<div class="n22-wrap"><div class="n22-visual">'+
        '<div class="n22-screen"><img data-n22="hero" alt="图文图片预览" hidden><div class="n22-loader" data-n22="loader" aria-live="polite"></div></div>'+
        '<div class="n22-pages" aria-label="切换四张图">'+
          ['三款同框','A 线描','B 花砖','C 纪念章'].map((text,i)=>'<button type="button" data-n22="page'+i+'" aria-pressed="false" disabled>'+text+'</button>').join('')+
        '</div>'+
        '<div class="n22-savebar"><button class="n22-button" type="button" data-n22="png" disabled>保存当前 PNG</button><button class="n22-link" type="button" data-n22="cancel">取消生成</button><span>1080 × 1440</span></div>'+
      '</div><div class="n22-copy">'+
        '<div class="n22-kicker"><span data-n22="label"></span><span>可编辑草稿</span></div>'+
        '<div class="n22-toggle" aria-label="选择文案角度"><button type="button" data-n22="tone0" aria-pressed="true">生活场景</button><button type="button" data-n22="tone1" aria-pressed="false">设计取舍</button></div>'+
        uiKeys.map((name,i)=>'<div class="n22-field"><div class="n22-fieldtop"><span>'+['标题','正文','标签'][i]+'</span><button type="button" data-n22="copy'+name+'">复制'+['标题','正文','标签'][i]+'</button></div>'+
        (i===0?'<input data-n22="title" type="text" aria-label="图文标题">':'<textarea data-n22="'+name+'" rows="'+(i===1?'8':'2')+'" aria-label="'+(i===1?'图文正文':'图文标签')+'"></textarea>')+'</div>').join('')+
        '<p class="n22-muted">整篇复制和打包时会附上 AI 生成标识。两种文案分别保留本轮修改</p>'+
        '<div class="n22-bottom"><button type="button" class="n22-button" data-n22="copyall">复制整篇</button><button type="button" class="n22-button n22-solid" data-n22="zip" disabled>下载图文 ZIP</button></div>'+
        '<textarea data-n22="manual" aria-label="可手动复制的整篇内容" readonly hidden></textarea>'+
        '<div class="n22-status" data-n22="info" role="status"></div>'+
      '</div></div>';
    find('label').textContent=d.theme+' · '+names[d.product]+' · 第 '+d.round+' 轮';
    function isLive(){return live.get(root)===handle&&shell.parentNode===root}
    function say(msg,err=false){if(!isLive())return;find('info').textContent=msg;find('info').classList.toggle('n22-bad',err)}
    function release(){
      for(const file of assets)URL.revokeObjectURL(file.url);
      assets=[];
    }
    function destroy(){
      ++run;controller?.abort();release();
      if(live.get(root)===handle)live.delete(root);
      shell.remove();
    }
    function refreshControls(){
      for(let j=0;j<4;j++)find('page'+j).disabled=!ready;
      find('png').disabled=!ready||phase!=='idle';
      find('zip').disabled=!ready||phase!=='idle';
      find('zip').textContent=phase==='zip'?'正在打包…':'下载图文 ZIP';
      find('cancel').hidden=phase==='idle'&&ready;
      find('cancel').textContent=phase==='zip'?'取消打包':phase==='render'?'取消生成':'重新生成';
      find('hero').hidden=!ready;
      find('loader').hidden=ready;
      find('loader').classList.toggle('n22-active',phase==='render');
    }
    function page(n){
      if(!ready||!assets[n]||!isLive())return;
      selected=n;find('hero').src=assets[n].url;
      find('hero').alt=d.theme+' · '+names[d.product]+' · '+(n===0?'三款同框':d.items[n-1].series)+' · AI 生成效果示意';
      for(let j=0;j<4;j++)find('page'+j).setAttribute('aria-pressed',String(n===j));
    }
    function edit(n){
      angle=n;
      uiKeys.forEach(k=>find(k).value=notes[n][k]);
      for(let k=0;k<2;k++)find('tone'+k).setAttribute('aria-pressed',String(k===n));
      find('manual').hidden=true;
    }
    function full(){
      return [notes[angle].title.trim(),notes[angle].body.trim(),notice,notes[angle].tags.trim()].filter(Boolean).join('\n\n');
    }
    async function copy(key){
      if(key!=='all'&&!find(key).value.trim()){say('请先填写想复制的文字',true);return}
      const text=key==='all'?full():find(key).value.trim()+(key==='body'?'\n\n'+notice:'');
      if(!text.trim()){say('请先填写想复制的文字',true);return}
      try{
        await navigator.clipboard.writeText(text);
        say('已复制'+({all:'整篇文案',title:'标题',body:'正文和 AI 标识',tags:'标签'})[key]);
      }catch{
        if(!isLive())return;
        const target=['title','tags'].includes(key)?find(key):find('manual');
        if(target===find('manual')){target.hidden=false;target.value=text}
        target.focus();target.select();say('已选中文字，请按 ⌘C 或 Ctrl+C 复制');
      }
    }
    function save(blob,name){
      if(!isLive())return;
      const link=doc.createElement('a');
      const url=URL.createObjectURL(blob);
      link.href=url;link.download=name;link.hidden=true;
      shell.append(link);link.click();link.remove();
      setTimeout(()=>URL.revokeObjectURL(url),15000);
      say('已生成 '+name+'，请查看浏览器下载');
    }
    function stop(){
      if(phase==='idle'){handle.ready=render();return}
      ++run;controller?.abort();
      if(!ready){
        release();
        find('loader').textContent='生成已取消，点击下方重新生成';
      }
      say(phase==='zip'?'已取消打包，未发起下载':'已取消生成');
      phase='idle';refreshControls();
    }
    async function render(){
      const marker=++run,active=()=>isLive()&&run===marker;
      ready=false;phase='render';release();refreshControls();
      const current=controller=new AbortController();
      find('loader').textContent='正在载入本轮的三款图案';
      try{
        const imgs=await Promise.all(d.items.map(it=>loadItem(it,current.signal)));
        if(!active())return false;
        const canvas=doc.createElement('canvas');canvas.width=W;canvas.height=H;
        const c=canvas.getContext('2d',{alpha:false});
        for(let j=0;j<4;j++){
          if(!active())return false;
          find('loader').textContent='正在绘制第 '+(j+1)+' 张，共 4 张';
          c.save();paint(c,d,imgs,j);c.restore();
          const blob=await new Promise(resolve=>canvas.toBlob(resolve,'image/png'));
          if(!active())return false;
          if(!blob)throw new Error('浏览器未能保存图片');
          assets.push({blob,url:URL.createObjectURL(blob)});
          await tick();
        }
        if(!active())return false;
        canvas.width=canvas.height=1;
        ready=true;phase='idle';refreshControls();page(0);
        try{await find('hero').decode()}catch{/* The visitor may already be viewing the next slide. */}
        if(!active())return false;
        say('整组包含四张图片、当前文案和来源说明');return true;
      }catch(e){
        if(!active())return false;
        current.abort();phase='idle';release();refreshControls();
        find('loader').textContent='没有生成图片';
        say(e.message?.includes('图案')?e.message:'无法读取当前图稿，请检查本机作品后重试',true);
        return false;
      }
    }
    async function downloadZip(){
      if(!ready||phase!=='idle')return;
      const marker=++run,active=()=>marker===run&&isLive();
      phase='zip';refreshControls();
      say('正在整理四张 PNG、文案和来源说明');
      const notesText=full();
      const info=[
        '江岸印象 · 小红书图文草稿',prefix,'设计时间 '+d.createdAt,
        'AI 生成 · 成品场景为效果示意。实际图案来自本轮自绘矢量稿，已裁去出血。',
        '图稿使用本工具绘制的题字和纹样。场景、纸张、织物和装饰由本地程序绘制。图文标题使用设备本地字体栅格化。',
        '仅供传播设计预览，印刷请使用对应 PDF 或 SVG。对外使用前请本人复核文字、素材和标识。',
        '方案记录 '+d.mode,
        '图文角度 '+['生活场景','设计取舍'][angle],
        ...d.items.map(it=>[it.id,it.series,it.material,it.size.width+' × '+it.size.height+' mm',it.source].join(' · '))
      ].join('\n');
      try{
        const blob=await archive([...assets.map((it,j)=>[fileNames[j],it.blob]),['图文文案.txt',notesText+'\n'],['素材来源说明.txt',info+'\n']],active);
        if(active()&&blob)save(blob,prefix+'_图文.zip');
      }catch(e){if(active())say('打包失败，可以单张下载并复制文案',true)}
      finally{if(active()){phase='idle';refreshControls()}}
    }
    uiKeys.forEach(key=>{
      find(key).oninput=()=>{notes[angle][key]=find(key).value;find('manual').hidden=true};
      find('copy'+key).onclick=()=>copy(key);
    });
    for(let j=0;j<4;j++)find('page'+j).onclick=()=>page(j);
    for(let j=0;j<2;j++)find('tone'+j).onclick=()=>edit(j);
    find('copyall').onclick=()=>copy('all');
    find('cancel').onclick=stop;
    find('png').onclick=()=>{if(ready)save(assets[selected].blob,prefix+'_'+fileNames[selected])};
    find('zip').onclick=downloadZip;
    edit(0);handle.ready=render();return handle;
  }
  window.Note22=Object.freeze({mount});
})();
