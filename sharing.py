"""Explicitly exchange one eligible public ballot. No model material travels."""
import base64
import json
import subprocess
from urllib.request import urlopen
from guest import db,stamp,dump,BASE

DOMAIN='https://saig.lantian.online'
COMMAND=['ssh','-o','BatchMode=yes','-o','ConnectTimeout=7','-o','StrictHostKeyChecking=yes','cloud',
         'SAIG22_DATA=/var/lib/saig22-vote/ballots PYTHONUTF8=1 /usr/bin/python3.11 -B /opt/saig22-vote/vote_exchange.py']

def setup():
    with db() as c:
        c.execute('CREATE TABLE IF NOT EXISTS links(id TEXT PRIMARY KEY, updated TEXT, messages TEXT, verified INTEGER)')

def status(c,uid):
    row=c.execute('SELECT * FROM links WHERE id=?',(uid,)).fetchone()
    if row is None: return None
    return dict(url=DOMAIN+BASE+uid+'/',verified=bool(row['verified']),updated=row['updated'],messages=json.loads(row['messages']))

def exchange(r,op,closed=None):
    uid=r['id']
    if r['demo']: raise ValueError('模拟演练仅限本机，不发送给云端')
    obj={'op':op,'id':uid}
    with db() as c:
        linked=status(c,uid)
        if op=='publish':
            sel=c.execute('SELECT meta,a,b,c,closed FROM polls WHERE id=?',(uid,)).fetchone()
            if sel['closed']: raise ValueError('本轮已结束')
            meta=json.loads(sel['meta'])
            if meta['demo']: raise ValueError('请切换到独立记录')
            meta['local']=False
            obj.update(meta=meta,art=[base64.b64encode(sel[x]).decode('ascii') for x in 'abc'])
        elif not linked: raise ValueError('本轮未发布')
        if op=='status':
            if type(closed)!=bool: raise ValueError('请指定是否结束本轮')
            obj['closed']=closed
    try:
        result=subprocess.run(COMMAND,input=dump(obj).encode(),stdout=subprocess.PIPE,
                              stderr=subprocess.DEVNULL,timeout=20,check=True)
        data=json.loads(result.stdout)
        if data.get('id')!=uid or type(data.get('votes')) is not list: raise ValueError()
    except (OSError,subprocess.SubprocessError,KeyError,ValueError,TypeError):
        raise ValueError('云端操作没有回执，请重试同步并核对本轮状态')
    verified=bool(linked and linked['verified'])
    if not verified or op=='publish':
        try:
            with urlopen(DOMAIN+BASE+uid+'/meta',timeout=6) as response:
                info=json.load(response)
                verified=info.get('local') is False and not info.get('demo') and info['closed']==data['closed']
        except (OSError,ValueError,KeyError): verified=False
    with db() as c:
        c.execute('INSERT OR REPLACE INTO links VALUES(?,?,?,?)',(uid,stamp(),dump(data['votes']),int(verified)))
        c.execute('UPDATE polls SET closed=? WHERE id=?',(int(data['closed']),uid))
