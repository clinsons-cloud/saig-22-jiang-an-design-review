"""Private feedback studio. A round freezes the tested product, artwork and evidence."""
from hashlib import sha256
from secrets import token_hex
import json
import re

import guest
import sharing
from booth import qr_svg
from guest import stamp,db,dump,poll,create_poll,incoming,text_field
from planner import PRODUCTS,NAME,CHOICES
from proof import public,new_design,BLOCK,CODES
from layout import render

METRICS=['views','likes','saves','shares','comments']
SERIES=list(NAME)
def setup():
    guest.init()
    sharing.setup()
    with db() as c:
        c.executescript('''
        CREATE TABLE IF NOT EXISTS studio(
          id TEXT PRIMARY KEY, root TEXT, parent TEXT, series TEXT, product TEXT,
          seq INTEGER, draft TEXT, demo INTEGER, reason TEXT, created TEXT);
        CREATE INDEX IF NOT EXISTS rounds ON studio(root,seq);
        CREATE TABLE IF NOT EXISTS samples(
          id TEXT, snapshot TEXT, created TEXT);
        ''')

def get(c,uid):
    if not isinstance(uid,str) or not re.fullmatch(guest.ID,uid): raise ValueError('请先选择一轮测试')
    r=c.execute('SELECT * FROM studio WHERE id=?',(uid,)).fetchone()
    if not r: raise ValueError('未找到本轮测试')
    return r

def draft(r):
    return json.loads(r['draft'])

def key(d,product):
    fields=[d[k] for k in ('version','theme','mode','plan','sizes')]+[product]
    return sha256(json.dumps(fields,sort_keys=True).encode()).hexdigest()

def make(c,d,product,parent=None,reason=None,demo=False):
    if not d['allowed']: raise PermissionError(BLOCK)
    if type(product)!=str or product not in PRODUCTS: raise ValueError('请先选择一件产品')
    series=key(d,product)
    if not parent and not demo:
        prior=c.execute('SELECT id FROM studio WHERE series=? AND demo=? ORDER BY rowid DESC LIMIT 1',(series,int(demo))).fetchone()
        if prior: return prior['id']
    uid=token_hex(16)
    root=parent['root'] if parent else uid
    seq=parent['seq']+1 if parent else 1
    codes=[k+str(list(PRODUCTS).index(product)+1) for k in SERIES]
    imgs=[]
    for code in codes:
        v,args=render(d,code)
        imgs.append(v.svg(*args))
    meta=dict(theme=d['theme'],title=d['printedTheme'],product=PRODUCTS[product],size=d['sizes'][product],
              seq=seq,options=NAME,demo=bool(demo),local=True)
    create_poll(c,uid,meta,imgs)
    c.execute('INSERT INTO studio VALUES(?,?,?,?,?,?,?,?,?,?)',
              (uid,root,parent['id'] if parent else '',series,product,seq,dump(d),int(demo),dump(reason),stamp()))
    return uid

def from_form(v):
    if type(v) is not dict: raise ValueError('请填写本轮数据')
    result={}
    for k in METRICS:
        x=v.get(k)
        if x is not None and (type(x) is not int or x<0 or x>100000000):
            raise ValueError('互动数据请填非负整数，未知可留空')
        result[k]=x
    lines=v.get('lines')
    if not isinstance(lines,list) or len(lines)>100: raise ValueError('最多录入 100 条去标识化留言')
    result['lines']=[text_field(t,180) for t in lines if t]
    if not any(x is not None for x in list(result.values())[:-1]) and not result['lines']:
        raise ValueError('请至少填写一个数字或一条真实反馈')
    return result

def demo_sample(r,phase):
    if type(phase) is not int or phase not in (1,2,3): raise ValueError('请选择一个模拟时点')
    cur=draft(r)['plan']['palette']
    tone='靛蓝' if cur!='靛蓝' else '赭红'
    p=PRODUCTS[r['product']]
    voices=['B 花砖最有江岸味，想看'+tone+'版','A 喜欢街灯，能不能换个清晨的感觉','B 要是有'+tone+'我愿意带一件',
            'C 喜欢邮戳一样的边，能做成渡轮吗','B 我也投花砖，想选'+tone,'B 这款'+p+'能小一点吗',
            'A 喜欢线条，想看清晨版','B 想放在书桌旁，选'+tone]
    metrics=[(126,14,6,2,2),(438,43,27,9,5),(986,95,66,21,8)][phase-1]
    return dict(zip(METRICS,metrics),lines=voices[:metrics[-1]],phase=phase)

def history(c,uid):
    return [dict(json.loads(v[0]),time=v[1]) for v in c.execute(
            'SELECT snapshot,created FROM samples WHERE id=? ORDER BY rowid DESC LIMIT 30',(uid,))]

def observations(xhs,friends):
    x=[]
    for line in (xhs or {}).get('lines',[]):
        match=re.match(r'^(?:选|投|喜欢|我选|我投)?\s*([ABCＡＢＣ])(?=$|[^a-zA-Z])',line,re.I)
        k=match.group(1).upper().translate(str.maketrans('ＡＢＣ','ABC')) if match else ''
        x.append(dict(choice=k,note=line,source='xhs'))
    return x+[dict(v,source='friends') for v in friends]

def tally(rows):
    counts={k:sum(v['choice']==k for v in rows) for k in SERIES}
    high=max(counts.values())
    win=[k for k in SERIES if high and counts[k]==high]
    return dict(counts=counts,lead=win[0] if len(win)==1 else '',n=sum(counts.values()),tie=bool(len(win)>1))

# Only explicit preferences are evidence. No percentages for buyers or inferred demand.
TARGETS={
    'palette':{'靛蓝':'蓝色|蓝调|靛蓝|深蓝|海蓝|藏蓝|冷色|偏蓝','赭红':'红色|砖红|赭红|暖色|暖调|偏红','松绿':'绿色|松绿|墨绿|青绿|偏绿','梅紫':'紫色|梅紫|淡紫|偏紫'},
    'tile':{'涟漪':'涟漪|水波|波纹','海棠':'海棠','菱花':'菱花|菱形'},
    'light':{'清晨':'清晨|早晨|晨光','斜阳':'斜阳|落日|夕阳','明月':'明月|月亮|夜景'},
    'badge':{'单车':'单车|自行车','风筝':'风筝','渡轮':'渡轮|轮船'},
    'resize':{'增大':'大一点|放大尺寸|加大尺寸|大一号','缩小':'小一点|减小尺寸|小一号|小巧一点'}
}
def analyze(r,xhs,friends):
    d=draft(r); rows=observations(xhs,friends)
    left=tally([v for v in rows if v['source']=='xhs'])
    right=tally(friends)
    ideas=[]
    for name,options in TARGETS.items():
        for value,expr in options.items():
            if d['plan'].get(name)==value: continue
            matches=[]
            for v in rows:
                for clause in re.split('[，。！；,!?？、]',v['note']):
                    if (re.search(expr,clause) and
                        not re.search(r'不|别|不要|拒绝|难看|讨厌|去掉|太|更换掉|换掉|反对|一般|丑|差|没|改掉|过于|换成别',clause)):
                        if name=='resize' and re.search(r'字|标题|线条|花纹',clause): continue
                        if name=='resize' and any(p in clause and p!=PRODUCTS[r['product']] for p in PRODUCTS.values()): continue
                        matches.append(v);break
            if not matches: continue
            if name=='resize':
                s=d['sizes'][r['product']]
                scale=1.1 if value=='增大' else .9
                try: new_design({'sizes':{r['product']:{k:round(s[k]*scale,1) for k in ('width','height')}}},d)
                except ValueError: continue
            ideas.append(dict(field=name,value=value,n=len(matches),
                 xhs=sum(v['source']=='xhs' for v in matches),friends=sum(v['source']=='friends' for v in matches),
                 quotes=[v['note'] for v in matches[:3]]))
    ideas.sort(key=lambda idea:(-idea['n'],-min(idea['xhs'],idea['friends'])))
    return dict(ideas=ideas,rows=rows,xhs=left,friends=right)

def revise(r,field,value):
    d=draft(r)
    if type(field)!=str or type(value)!=str or field not in TARGETS or value not in TARGETS[field]: raise ValueError('请先确认一个改动')
    if field=='resize':
        s=d['sizes'][r['product']]
        scale=1.1 if value=='增大' else .9
        change={k:round(s[k]*scale,1) for k in ('width','height')}
        return new_design({'sizes':{r['product']:change}},d)
    if d['plan'][field]==value: raise ValueError('与本轮相同，请换一个改动')
    d['plan'][field]=value
    if field=='palette':
        order=CHOICES[field]
        d['variant']=(order.index(value)-order.index(d['requested'][field]))%4
    else:
        # Preserve the actual model output and carry user overrides on future size edits.
        d['artEdits']={**d.get('artEdits',{}),field:value}
    d['designId']=token_hex(12)
    d['createdAt']=stamp()
    return d

def latest(c,r):
    data=history(c,r['id'])
    link=sharing.status(c,r['id'])
    votes=link['messages'] if link else incoming(c,r['id'])
    return data,votes,analyze(r,data[0] if data else None,votes)

def brief(c,r):
    d=draft(r)
    return dict(id=r['id'],seq=r['seq'],product=r['product'],productLabel=PRODUCTS[r['product']],
                theme=d['theme'],plan=d['plan'],size=d['sizes'][r['product']],demo=bool(r['demo']),
                created=r['created'],parent=r['parent'],reason=json.loads(r['reason']))

def present(c,r,register):
    uid=r['id']
    d=draft(r)
    register(d)
    snapshots,friends,summary=latest(c,r)
    body=brief(c,r)
    link=sharing.status(c,uid)
    if link:
        body.update(synced=link['updated'],cloud=True,siteReady=link['verified'],excluded=len(incoming(c,uid)))
    if link and link['verified']:
        body['shareQR']=qr_svg(link['url'])
    previous=None
    if r['parent']:
        prev=get(c,r['parent'])
        previous=brief(c,prev)
        previous['summary']={k:v for k,v in latest(c,prev)[2].items() if k in ('xhs','friends')}
    rounds=[brief(c,it) for it in c.execute('SELECT * FROM studio WHERE root=? ORDER BY seq',(r['root'],))]
    return dict(body,design=public(d),snapshots=snapshots,summary=summary,previous=previous,
                rounds=rounds,closed=poll(c,uid)['closed'],path=link['url'] if link and link['verified'] else guest.BASE+uid+'/',local=not link)

def handle(data,read,register):
    op=data.get('op')
    if op in ('publish','sync','toggle'):
        with db() as c:
            current=get(c,data.get('id'))
            linked=sharing.status(c,current['id'])
        if op=='publish' or op=='sync' or linked:
            if op=='publish' and data.get('confirmed') is not True: raise ValueError('请先确认公开范围')
            sharing.exchange(current,{'publish':'publish','sync':'read','toggle':'status'}[op],data.get('closed'))
            op='get'
    with db() as c:
        if op=='list':
            return {'items':[brief(c,r) for r in c.execute('SELECT * FROM studio ORDER BY rowid DESC LIMIT 150')]}
        c.execute('BEGIN IMMEDIATE')
        if op=='open':
            d=read(data.get('designId'))
            r=get(c,make(c,d,data.get('product','magnet')))
        else:
            r=get(c,data.get('id'))
        uid=r['id']
        if op=='simulate':
            if not r['demo'] or data.get('fresh') is True:
                uid=make(c,draft(r),r['product'],demo=True)
                r=get(c,uid)
            phase=data.get('phase',3)
            sim=demo_sample(r,phase)
            if not history(c,uid) or history(c,uid)[0].get('phase')!=phase:
                c.execute('INSERT INTO samples VALUES(?,?,?)',(uid,dump(sim),stamp()))
        elif op=='record':
            if r['demo']: raise ValueError('请先返回正式记录，演练区不接收外部数据')
            if poll(c,uid)['closed']: raise ValueError('本轮已结束')
            v=from_form(data.get('values'))
            s=history(c,uid)
            if not s or any(s[0].get(k)!=x for k,x in v.items()):
                c.execute('INSERT INTO samples VALUES(?,?,?)',(uid,dump(v),stamp()))
        elif op=='toggle':
            if type(data.get('closed'))!=bool: raise ValueError('请指定本轮状态')
            c.execute('UPDATE polls SET closed=? WHERE id=?',(int(data['closed']),uid))
        elif op=='next':
            old=c.execute('SELECT * FROM studio WHERE parent=?',(uid,)).fetchone()
            if old: raise ValueError('这版已有下一轮，请切到最新版本继续改版')
            field=data.get('field'); val=data.get('value')
            d=revise(r,field,val)
            prev=latest(c,r)[2]
            evidence=next((i for i in prev['ideas'] if i['field']==field and i['value']==val),None)
            if data.get('suggested') and not evidence: raise ValueError('反馈有变化，请刷新后核对')
            reason=dict(field=field,value=val,evidence=evidence,xhs=prev['xhs'],friends=prev['friends'],
                        why=text_field(data.get('why',''),100))
            r=get(c,make(c,d,r['product'],r,reason,r['demo']))
        elif op not in ['get','open']:
            raise ValueError('操作无效')
        return present(c,r,register)
