"""A small physical-unit path scene, shared by SVG and ReportLab PDF output."""
from contextlib import contextmanager
from xml.sax.saxutils import escape, quoteattr
from math import cos,sin,pi
from pathlib import Path
from io import BytesIO
import sys
import re

PT = 72/25.4

def pdf_impl():
    try:
        from reportlab.pdfgen.canvas import Canvas
    except ImportError:
        # Optional pre-installed local Python runtime. No downloads or installs.
        target=Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies/python'
        for p in (target/'lib').glob('python*/site-packages'):
            if (p/'reportlab').is_dir(): sys.path.append(str(p))
        from reportlab.pdfgen.canvas import Canvas
    return Canvas

def number(x):
    return ('%.5f'%x).rstrip('0').rstrip('.') or '0'

def decode(path):
    if not isinstance(path,str):
        return path
    tokens=re.findall(r'[MLCZ]|-?(?:\d*\.)?\d+(?:e[+-]?\d+)?',path,re.I)
    out=[]
    i=0
    op=None
    while i<len(tokens):
        if tokens[i] in 'MLCZ':
            op=tokens[i]
            i+=1
        n={'M':2,'L':2,'C':6,'Z':0}[op]
        out.append((op,*map(float,tokens[i:i+n])))
        i+=n
        if op=='M': op='L'
        if op=='Z': op=None
    return out

def path_data(path):
    return ''.join(k+' '.join(number(t) for t in v) for k,*v in path)

class Art:
    def __init__(self):
        self.commands=[]
        self.forms={}
        self.scale=1
        self.minLine=999
    @contextmanager
    def frame(self,x=0,y=0,scale=1,angle=0,label='',sy=None):
        sy=scale if sy is None else sy
        self.commands.append(('open',x,y,scale,sy,angle,label))
        prev=self.scale
        self.scale*=min(abs(scale),abs(sy))
        try:
            yield self
        finally:
            self.commands.append(('close',))
            self.scale=prev
    def path(self,d,fill=None,stroke=None,lw=1):
        if stroke:
            lw=max(.16/self.scale,lw)
            self.minLine=min(self.minLine,lw*self.scale)
        self.commands.append(('path',decode(d),fill,stroke,lw))
    def line(self,x1,y1,x2,y2,col,lw=1):
        self.path([('M',x1,y1),('L',x2,y2)],None,col,lw)
    def poly(self,coords,fill=None,stroke=None,lw=1,close=True):
        self.path([('M',*coords[0])]+[('L',*p) for p in coords[1:]]+([('Z',)] if close else []),fill,stroke,lw)
    def circle(self,x,y,r,fill=None,stroke=None,lw=1,ry=None):
        ry=r if ry is None else ry
        k=.55228474983
        self.path([('M',x+r,y),('C',x+r,y+k*ry,x+k*r,y+ry,x,y+ry),('C',x-k*r,y+ry,x-r,y+k*ry,x-r,y),
                   ('C',x-r,y-k*ry,x-k*r,y-ry,x,y-ry),('C',x+k*r,y-ry,x+r,y-k*ry,x+r,y),('Z',)],fill,stroke,lw)
    def rect(self,x,y,w,h,fill=None,stroke=None,lw=1,r=0):
        if not r:
            self.poly([(x,y),(x+w,y),(x+w,y+h),(x,y+h)],fill,stroke,lw)
            return
        r=min(w/2,h/2,r)
        k=.44771525
        X=x+w;Y=y+h
        self.path([('M',x+r,y),('L',X-r,y),('C',X-k*r,y,X,y+k*r,X,y+r),
                   ('L',X,Y-r),('C',X,Y-k*r,X-k*r,Y,X-r,Y),
                   ('L',x+r,Y),('C',x+k*r,Y,x,Y-k*r,x,Y-r),('L',x,y+r),('C',x,y+k*r,x+k*r,y,x+r,y),('Z',)],fill,stroke,lw)
    def define(self,name,length,painter):
        form=Art()
        form.scale=length/100
        painter(form)
        self.minLine=min(self.minLine,form.minLine)
        self.forms[name]=form
    def use(self,name,x,y,length):
        self.commands.append(('use',name,x,y,length))
    def _svg(self):
        out=[]
        for op,*data in self.commands:
            if op=='open':
                x,y,sx,sy,a,label=data
                label=(' data-layer='+quoteattr(label)) if label else ''
                out.append(f'<g{label} transform="translate({number(x)} {number(y)}) rotate({number(a)}) scale({number(sx)} {number(sy)})">')
            elif op=='close':
                out.append('</g>')
            elif op=='use':
                name,x,y,length=data
                out.append(f'<use xlink:href="#{name}" transform="translate({number(x)} {number(y)}) scale({number(length/100)})"/>')
            else:
                path,fill,stroke,lw=data
                s=f' stroke="{stroke}" stroke-width="{number(lw)}"' if stroke else ''
                out.append(f'<path fill="{fill or "none"}"{s} d="{path_data(path)}"/>')
        return ''.join(out)
    def svg(self,w,h,b,title,description):
        W,H=number(w+2*b),number(h+2*b)
        defs=''.join(f'<g id="{key}">{form._svg()}</g>' for key,form in self.forms.items())
        return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}mm" height="{H}mm" viewBox="{-b} {-b} {W} {H}" stroke-linejoin="round" stroke-linecap="round">'
                f'<title>{escape(title)}</title><desc>{escape(description)}</desc><defs>{defs}</defs>{self._svg()}</svg>').encode()
    def _pdf(self,c):
        c.setLineJoin(1)
        c.setLineCap(1)
        for op,*data in self.commands:
            if op=='open':
                x,y,sx,sy,a,label=data
                c.saveState()
                c.translate(x,y)
                c.rotate(a)
                c.scale(sx,sy)
            elif op=='close':
                c.restoreState()
            elif op=='use':
                name,x,y,length=data
                c.saveState()
                c.translate(x,y)
                c.scale(length/100,length/100)
                c.doForm(name)
                c.restoreState()
            else:
                path,fill,stroke,lw=data
                if stroke:
                    c.setStrokeColor(stroke)
                    c.setLineWidth(lw)
                if fill:
                    c.setFillColor(fill)
                p=c.beginPath()
                for k,*args in path:
                    {'M':p.moveTo,'L':p.lineTo,'C':p.curveTo,'Z':p.close}[k](*args)
                c.drawPath(p,stroke=int(bool(stroke)),fill=int(bool(fill)),fillMode=1)
    def pdf(self,w,h,b,title,description):
        buf=BytesIO()
        W,H=(w+2*b)*PT,(h+2*b)*PT
        trim=(b*PT,b*PT,(w+b)*PT,(h+b)*PT)
        c=pdf_impl()(buf,pagesize=(W,H),trimBox=trim,cropBox=(0,0,W,H),bleedBox=(0,0,W,H),
                     pageCompression=1,invariant=1,pdfVersion=(1,4))
        c.setTitle(title)
        c.setCreator('Jiang An Impressions')
        if getattr(self,'designed',None):
            value='D:'+re.sub(r'[^0-9]', '',self.designed[:19])+"+08'00'"
            c.setDateFormatter(lambda *args:value)
        c.setAuthor('江岸印象 · AI 生成')
        c.setSubject(description)
        for key,form in self.forms.items():
            c.beginForm(key,-1,-1,101,101)
            form._pdf(c)
            c.endForm()
        c.saveState()
        c.transform(PT,0,0,-PT,b*PT,H-b*PT)
        self._pdf(c)
        c.restoreState()
        c.showPage()
        c.save()
        return buf.getvalue()
