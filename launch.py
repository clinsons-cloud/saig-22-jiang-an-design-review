"""macOS launcher. The helper opens only this service and does not write files."""
import json
import os
import sys
import threading
import urllib.request
import webbrowser
from pathlib import Path
from time import sleep

URL='http://127.0.0.1:8722/'
ROOT=Path(__file__).resolve().parent

def running():
    try:
        with urllib.request.urlopen(URL+'api/status',timeout=.7) as r:
            return json.loads(r.read(3000)).get('service')=='jiang-an-22'
    except Exception:
        return False

def browse():
    for _ in range(30):
        if running():
            webbrowser.open(URL)
            return
        sleep(.15)
    print('浏览器未能自动打开。请检查本机端口 8722，确认控制台显示服务已启动。')

def main():
    if running():
        webbrowser.open(URL)
        return
    threading.Thread(target=browse,daemon=True).start()
    import serve
    try:
        serve.main()
    except OSError:
        raise SystemExit('本机端口 8722 已被占用，未停止任何现有进程。请确认本机服务状态。')

if __name__=='__main__': main()
