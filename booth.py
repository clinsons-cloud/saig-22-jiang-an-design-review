"""Opt-in, single-round guest pages for a trusted Wi-Fi. Never started at boot."""
from http.server import ThreadingHTTPServer
import ipaddress
import re
import subprocess
import threading
import time

import guest

def mac_wifi_ip():
    try:
        route=subprocess.check_output(['/sbin/route','-n','get','default'],text=True,timeout=3,stderr=subprocess.DEVNULL)
        nic=re.search(r'interface:\s*(en\d+)\b', route)
        if nic:
            s=subprocess.check_output(['/usr/sbin/ipconfig','getifaddr',nic[1]],text=True,timeout=3,stderr=subprocess.DEVNULL).strip()
            addr=ipaddress.IPv4Address(s)
            if any(addr in ipaddress.ip_network(n) for n in ('192.168.0.0/16','10.0.0.0/8','172.16.0.0/12')):
                return str(addr)
    except (ValueError, OSError,subprocess.SubprocessError): pass
    raise ValueError('请先连接可信的本地 Wi-Fi，并确认主网络为私有地址')

def qr_svg(link):
    from reportlab.graphics.barcode import qrencoder as qr
    q=qr.QRCode(None,qr.QRErrorCorrectLevel.M)
    q.addData(link);q.make();n=q.getModuleCount()
    path=''.join('M%d %dh1v1h-1z'%(x+4,y+4) for y in range(n) for x in range(n) if q.isDark(y,x))
    return '<svg xmlns="http://www.w3.org/2000/svg" aria-label="同网试选二维码" viewBox="0 0 %d %d" shape-rendering="crispEdges"><rect width="100%%" height="100%%" fill="white"/><path d="%s"/></svg>'%(n+8,n+8,path)

class Booth:
    def __init__(self):
        self.lock=threading.Lock()
        self.server=None
        self.uid=''
        self.end=0
        self.active_url=''
        self.qr=''

    def stop(self):
        if self.server:
            srv=self.server
            self.server=None;self.uid='';self.end=0
            srv.shutdown();srv.server_close()

    def expire(self,srv):
        with self.lock:
            if self.server is srv: self.stop()

    def check(self,uid):
        if not self.server or self.end<=time.monotonic(): return {'active':False}
        if self.uid!=uid: return {'active':False,'other':True}
        return dict(active=True,url=self.active_url,seconds=max(0,int(self.end-time.monotonic())),qr=self.qr)

    def operate(self,uid,op,parent):
        with self.lock:
            if op=='lanOff' and self.uid==uid: self.stop()
            if op!='lanOn': return self.check(uid)
            with guest.db() as c:
                if guest.poll(c,uid)['closed']: raise ValueError('本轮已结束，请先重新开放')
            if self.check(uid)['active']: return self.check(uid)
            host=mac_wifi_ip()
            self.stop()
            path=guest.BASE+uid
            class ReadVote(parent):
                def setup(self):
                    super().setup()
                    self.connection.settimeout(8)
                def valid(self):
                    if self.server is not booth.server or time.monotonic()>=booth.end: return False
                    base='%s:%d'%(host,self.server.server_port)
                    if self.headers.get('Host')!=base: return False
                    if self.command=='POST':
                        return self.path==path+'/vote' and self.headers.get('Origin')=='http://'+base
                    return self.command in ('GET','HEAD') and self.path in (
                        path,path+'/',path+'/meta',path+'/A.svg',path+'/B.svg',path+'/C.svg',
                        guest.BASE+'guest.css',guest.BASE+'guest.js')
            booth=self
            try: srv=ThreadingHTTPServer((host,0),ReadVote)
            except OSError: raise ValueError('无法开启本轮同网投票，请检查本机网络')
            self.active_url='http://%s:%d%s/'%(host,srv.server_port,path)
            try: self.qr=qr_svg(self.active_url)
            except Exception:
                srv.server_close()
                raise ValueError('未能生成本轮二维码，请检查打印组件')
            self.server=srv;self.uid=uid;self.end=time.monotonic()+1200
            threading.Thread(target=srv.serve_forever,daemon=True).start()
            timer=threading.Timer(1200,self.expire,(srv,))
            timer.daemon=True;timer.start()
            return self.check(uid)
