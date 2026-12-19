"""Anonymous single-round voting. No access to the studio or to the model."""
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import re
import sqlite3
from contextlib import contextmanager

HERE=Path(__file__).resolve().parent
DATA=Path(os.environ.get('SAIG22_DATA', str(Path.home()/'Library/Application Support/SAIG22')))
ID=r'[0-9a-f]{32}'
BASE='/v22/'
def stamp():
    return dt.datetime.now(dt.timezone(dt.timedelta(hours=8))).isoformat(timespec='seconds')

def dump(v):
    return json.dumps(v,ensure_ascii=False,separators=(',',':'))

def init():
    DATA.mkdir(mode=0o700,parents=True,exist_ok=True)
    if DATA.is_symlink() or DATA.stat().st_mode&0o077:
        raise RuntimeError('投票目录须为本人私有目录')
    file=DATA/'rounds.sqlite3'
    if not file.exists(): file.touch(mode=0o600,exist_ok=True)
    if file.is_symlink() or file.stat().st_mode&0o077:
        raise RuntimeError('投票数据仅允许本人访问')
    with db() as c:
        c.executescript('''
        CREATE TABLE IF NOT EXISTS polls(
          id TEXT PRIMARY KEY, meta TEXT NOT NULL, a BLOB, b BLOB, c BLOB,
          closed INTEGER DEFAULT 0, created TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS votes(
          id TEXT NOT NULL, who TEXT NOT NULL, choice TEXT NOT NULL,
          note TEXT NOT NULL, created TEXT NOT NULL, PRIMARY KEY(id,who));
        ''')

@contextmanager
def db():
    conn=sqlite3.connect(str(DATA/'rounds.sqlite3'),timeout=6)
    conn.row_factory=sqlite3.Row
    try:
        with conn: yield conn
    finally: conn.close()

def text_field(s,n):
    if not isinstance(s,str) or len(s)>n or re.search(r'[\x00-\x1f\x7f\ud800-\udfff]',s):
        raise ValueError('请缩短内容并使用普通文字')
    if re.search(r'\d{7,}|[\w.+-]+@[\w.-]+\.\w+|https?://|微信号|手机号|电话号',s,re.I):
        raise ValueError('请先去掉联系方式、链接和个人信息')
    return s.strip()

def create_poll(c,uid,meta,imgs):
    c.execute('INSERT INTO polls(id,meta,a,b,c,created) VALUES(?,?,?,?,?,?)',
              (uid,dump(meta),*imgs,stamp()))

def poll(c,uid):
    r=c.execute('SELECT meta,closed FROM polls WHERE id=?',(uid,)).fetchone()
    if not r: raise ValueError('投票链接不存在，请确认网址')
    return dict(json.loads(r['meta']),closed=bool(r['closed']))

def vote(c,uid,data):
    if not isinstance(data,dict): raise ValueError('请选择一个设计')
    key=data.get('browser')
    if not isinstance(key,str) or not re.fullmatch(ID,key): raise ValueError('请允许本网页保存投票标记')
    choice=data.get('choice')
    if choice not in ['A','B','C']: raise ValueError('请选择一款作品')
    note=text_field(data.get('note',''),140)
    if poll(c,uid)['closed']: raise ValueError('本轮已经结束')
    who=hashlib.sha256((uid+key).encode()).hexdigest()
    old=c.execute('SELECT choice,note FROM votes WHERE id=? AND who=?',(uid,who)).fetchone()
    if not old and c.execute('SELECT count(*) FROM votes WHERE id=?',(uid,)).fetchone()[0]>=2000:
        raise ValueError('本轮已收满，请稍后联系发起人')
    if not old or (old['choice'],old['note'])!=(choice,note):
        c.execute('INSERT OR REPLACE INTO votes VALUES(?,?,?,?,?)',(uid,who,choice,note,stamp()))
    return dict(saved=True,changed=bool(old),choice=choice)

def incoming(c,uid):
    return [dict(r) for r in c.execute('SELECT choice,note,created FROM votes WHERE id=? ORDER BY created DESC,rowid DESC',(uid,))]

def guest(h,route):
    """Only this allowlist is available to participants."""
    m=re.fullmatch(BASE+'('+ID+r')(/(?:meta|vote|[ABC]\.svg))?/?',route)
    if h.command in ('GET','HEAD') and route in (BASE+'guest.css',BASE+'guest.js'):
        name=route.split('/')[-1]
        mime='text/css' if name.endswith('css') else 'application/javascript'
        return h.reply((HERE/'site'/name).read_bytes(),mime+'; charset=utf-8')
    if not m: return h.reject(404,'请打开完整的投票链接')
    uid,part=m.groups()
    with db() as c:
        if h.command in ('GET','HEAD'):
            if not part:
                return h.reply((HERE/'site/guest.html').read_bytes(),'text/html; charset=utf-8')
            if part=='/meta': return h.send_json(poll(c,uid))
            if part.endswith('.svg'):
                r=c.execute('SELECT a,b,c FROM polls WHERE id=?',(uid,)).fetchone()
                if r: return h.reply(r[part[1].lower()],'image/svg+xml; charset=utf-8')
        if h.command=='POST' and part=='/vote':
            if h.headers.get_content_type()!='application/json': return h.reject(415,'需要 JSON 数据')
            n=int(h.headers.get('Content-Length','0'))
            if not 0<n<=2048: return h.reject(413,'请缩短留言')
            data=json.loads(h.rfile.read(n))
            c.execute('BEGIN IMMEDIATE')
            result=vote(c,uid,data)
            c.commit()
            return h.send_json(result)
    return h.reject(404,'无此投票入口')
