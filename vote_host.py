"""HTTPS reverse proxy target. Only the anonymous ballot subset is installed."""
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import urlsplit
import json
import guest

class Visitor(BaseHTTPRequestHandler):
    server_version='JIANGAN'
    sys_version=''
    def setup(self):
        super().setup()
        self.connection.settimeout(10)
    def log_message(self,*args): pass
    def reply(self,raw,mime,code=200):
        self.send_response(code)
        self.send_header('Content-Type',mime)
        self.send_header('Content-Length',str(len(raw)))
        self.send_header('Cache-Control','private, no-store')
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('X-Robots-Tag','noindex, nofollow, noarchive')
        self.send_header('Referrer-Policy','no-referrer')
        self.send_header('Cross-Origin-Resource-Policy','same-origin')
        self.send_header('Content-Security-Policy',"default-src 'none'; script-src 'self'; style-src 'self'; connect-src 'self'; img-src 'self' data:; object-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'")
        self.end_headers()
        if self.command!='HEAD': self.wfile.write(raw)
    def send_json(self,obj,code=200):
        self.reply(guest.dump(obj).encode(),'application/json; charset=utf-8',code)
    def reject(self,code,msg):
        self.send_json({'error':msg},code)
    def dispatch(self):
        try:
            if self.headers.get('Host')!='saig.lantian.online':
                return self.reject(403,'请从分享页进入')
            if self.command=='POST' and self.headers.get('Origin')!='https://saig.lantian.online':
                return self.reject(403,'请从分享页投票')
            guest.guest(self,urlsplit(self.path).path)
        except (ConnectionResetError,BrokenPipeError,TimeoutError): pass
        except (ValueError,TypeError,UnicodeError,RecursionError) as e:
            msg=str(e)
            self.reject(400,msg if msg and '\u4e00'<=msg[0]<='\u9fff' and len(msg)<60 else '请检查选款和留言')
        except Exception:
            self.reject(503,'暂时未保存，请稍后再试')
    do_GET=do_POST=do_HEAD=dispatch

if __name__=='__main__':
    guest.init()
    ThreadingHTTPServer(('127.0.0.1',18822),Visitor).serve_forever()
