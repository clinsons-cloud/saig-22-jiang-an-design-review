#!/usr/bin/env python3
"""Loopback-only development server for the local #22 proofing tool."""
from collections import OrderedDict,Counter
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import argparse
import json
import re
import sys
import threading
import urllib.parse
import guest
import feedback
from booth import Booth
LAN=Booth()

from planner import MODEL,ROOT,VER,settings,size_contract,PRESETS
from vectors import pdf_impl
from layout import render
from proof import new_design,public,export,BLOCK,CODES

SITE=ROOT/'site'
CACHE=OrderedDict()
LOCK=threading.Lock()
MODEL_LOCK=threading.Semaphore(1)
OUTPUT=threading.Lock()
COUNTERS=Counter()
STATIC={'/':('index.html','text/html'), '/index.html':('index.html','text/html'),
        '/app.js':('app.js','application/javascript'),'/app.css':('app.css','text/css')}

for name in ('studio.js','studio.css','note.js','note.css'):
    STATIC['/'+name]=(name,'application/javascript' if name.endswith('.js') else 'text/css')
STATIC['/studio']=('studio.html','text/html')

def register(d):
    with LOCK:
        CACHE[d['designId']]=d
        CACHE.move_to_end(d['designId'])
        if len(CACHE)>96: CACHE.popitem(last=False)

class MissingDesign(Exception):
    pass

def read_design(key):
    if not isinstance(key,str) or not re.fullmatch('[0-9a-f]{24}',key): raise MissingDesign
    with LOCK:
        if key not in CACHE: raise MissingDesign
        CACHE.move_to_end(key)
        return CACHE[key]

def generate(value):
    if not isinstance(value,dict): raise ValueError('请求格式无效')
    old=read_design(value['designId']) if 'designId' in value else None
    ai=value.get('useAI') is True
    if ai:
        if not MODEL_LOCK.acquire(blocking=False):
            raise ValueError('当前模型请求尚未完成，请稍后再试')
        try:
            draft=new_design(value,old)
        finally:
            MODEL_LOCK.release()
    else:
        draft=new_design(value,old)
    # Check all target geometries before publishing a design or counting a valid response.
    for code in CODES:
        v,_=render(draft,code)
        if len(v.commands)<5: raise ValueError('矢量画面不完整')
    with LOCK:
        CACHE[draft['designId']]=draft
        if len(CACHE)>96: CACHE.popitem(last=False)
        if ai: COUNTERS[draft['mode']]+=1
        COUNTERS['designs']+=1
    return public(draft)

class Handler(BaseHTTPRequestHandler):
    server_version='JiangAn/1'
    sys_version=''
    def log_message(self,*args):
        pass
    def reply(self,raw,mime,code=200,filename=None):
        self.send_response(code)
        self.send_header('Content-Type',mime)
        self.send_header('Content-Length',str(len(raw)))
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Referrer-Policy','no-referrer')
        self.send_header('Cross-Origin-Resource-Policy','same-origin')
        self.send_header('Content-Security-Policy',"default-src 'none'; script-src 'self'; style-src 'self' 'unsafe-inline'; connect-src 'self'; img-src 'self' blob: data:; object-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'")
        if filename:
            encoded=urllib.parse.quote(filename,safe='')
            self.send_header('Content-Disposition',"attachment; filename*=UTF-8''"+encoded)
        self.end_headers()
        if self.command!='HEAD':
            self.wfile.write(raw)
    def send_json(self,body,code=200):
        return self.reply(json.dumps(body,ensure_ascii=False,allow_nan=False).encode(),'application/json; charset=utf-8',code)
    def reject(self,code,hint):
        return self.send_json({'error':hint},code)
    def valid(self):
        host=self.headers.get('Host','')
        port=self.server.server_port
        if host not in (f'127.0.0.1:{port}',f'localhost:{port}'):
            return False
        if self.command in ('GET','HEAD') and (urllib.parse.urlsplit(self.path).path in ('/','/index.html','/studio') or re.fullmatch(r'/v22/[0-9a-f]{32}/?',urllib.parse.urlsplit(self.path).path)) and self.headers.get('Sec-Fetch-Mode')=='navigate' and self.headers.get('Sec-Fetch-Dest')=='document':
            return True
        return self.headers.get('Origin','http://'+host)=='http://'+host and self.headers.get('Sec-Fetch-Site','none') in ('same-origin','none')
    def dispatch(self):
        if not self.valid():
            return self.reject(403,'请在本机入口操作')
        route=urllib.parse.urlsplit(self.path).path
        if route.startswith(guest.BASE):
            return guest.guest(self,route)
        if route=='/api/studio' and self.command=='POST':
            if self.headers.get_content_type()!='application/json': return self.reject(415,'需要 JSON 数据')
            size=int(self.headers.get('Content-Length','0'))
            if not 1<=size<=90000: return self.reject(413,'请缩短留言清单')
            data=json.loads(self.rfile.read(size))
            if type(data)!=dict: return self.reject(400,'请检查操作参数')
            uid=data.get('id')
            if data.get('op') in ('lanStatus','lanOff','lanOn'):
                if type(uid)!=str or not re.fullmatch(guest.ID,uid): return self.reject(400,'请选择有效的投票轮次')
                return self.send_json(LAN.operate(uid,data['op'],Handler))
            answer=feedback.handle(data,read_design,register)
            if (data.get('op')=='toggle' and answer.get('closed')) or data.get('op')=='publish': LAN.operate(uid,'lanOff',Handler)
            return self.send_json(answer)
        if self.command in ('GET','HEAD'):
            if route in STATIC:
                name,mime=STATIC[route]
                p=SITE/name
                if p.is_file() and not p.is_symlink():
                    return self.reply(p.read_bytes(),mime+'; charset=utf-8')
            if route=='/api/status':
                with LOCK:
                    counters={k:COUNTERS[k] for k in ('designs','model','fallback','pdf','svg','csv','zip')}
                return self.send_json({'service':'jiang-an-22','version':VER,'model':MODEL,
                       'configured':bool(settings()),'sizes':size_contract(),'presets':list(PRESETS),'counts':counters})
            match=re.fullmatch(r'/api/preview/([0-9a-f]{24})/([ABC][123])\.svg',route)
            if match:
                draft=read_design(match[1])
                if not draft['allowed']: raise PermissionError(BLOCK)
                v,args=render(draft,match[2])
                return self.reply(v.svg(*args),'image/svg+xml; charset=utf-8')
        elif self.command=='POST' and route in ('/api/design','/api/export'):
            if self.headers.get_content_type()!='application/json': return self.reject(415,'需要 JSON 数据')
            length=int(self.headers.get('Content-Length','0'))
            if not 1<=length<=4096: return self.reject(413,'请求大小无效')
            payload=json.loads(self.rfile.read(length))
            if type(payload) is not dict: return self.reject(400,'请求格式无效')
            if route=='/api/design':
                return self.send_json(generate(payload))
            if set(payload)-{'designId','format','item'}: return self.reject(400,'包含未支持的导出选项')
            draft=read_design(payload.get('designId'))
            fmt=payload.get('format')
            with OUTPUT: raw,mime,filename=export(draft,fmt,payload.get('item'))
            with LOCK: COUNTERS[fmt]+=1
            return self.reply(raw,mime,filename=filename)
        return self.reject(404,'此地址没有内容')
    def request_handler(self):
        try:
            self.dispatch()
        except (ConnectionResetError,BrokenPipeError):
            pass
        except MissingDesign:
            self.reject(410,'此版已离开本机内存，请重新生成')
        except PermissionError:
            self.reject(409,BLOCK)
        except (json.JSONDecodeError,UnicodeError):
            self.reject(400,'无法读取 JSON 数据')
        except ValueError as e:
            message=str(e)
            self.reject(400,message if re.search('[一-龥]',message) and len(message)<130 else '输入格式不正确')
        except Exception:
            self.reject(500,'本机未能生成文件，请重新生成或检查运行环境')
    do_GET=do_POST=do_HEAD=request_handler

def main():
    parser=argparse.ArgumentParser(description='江岸印象 · 老街文创图案设计助手')
    parser.add_argument('--port',type=int,default=8722)
    port=parser.parse_args().port
    try:
        pdf_impl()
    except ImportError:
        raise SystemExit('需要 Python 3.9 或更高版本及 ReportLab 4.x 才能生成 PDF，请使用本机启动入口。')
    feedback.setup()
    httpd=ThreadingHTTPServer(('127.0.0.1',port),Handler)
    print('江岸印象本机服务 · http://127.0.0.1:%d/ · 关闭窗口或按 Ctrl+C 停止'%port,flush=True)
    try: httpd.serve_forever()
    except KeyboardInterrupt: pass
    finally: httpd.server_close()

if __name__=='__main__': main()
