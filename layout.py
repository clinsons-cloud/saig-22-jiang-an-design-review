"""Millimetre layouts. Output and thumbnail come from the same original paths."""
from illustration import COLORS,TILES,scene,tile,badge,star,bird
from lettering import heading,label,ai_mark,HAN
from vectors import Art
from planner import NAME,PRODUCTS,MODEL,VER,PRESETS

def printed_theme(theme):
    return theme if len(theme)<=6 and all(ch in HAN for ch in theme) else '江岸'

def colors(plan,series):
    key=plan['palette']
    if series=='B': return TILES[key]
    c=COLORS[key]
    if series=='C':
        # Warm travel label on a deep contrasting ground.
        return (c[0],c[1],c[2],('#C8432A' if key!='赭红' else '#A73625'),c[4],c[5],c[6])
    return c

def motif(v,fn,x,y,size,plan,pal,theme='',small=False):
    with v.frame(x-size/2,y-size/2,size/100,label='主题图形'):
        if fn==badge: fn(v,plan,pal,theme,small)
        else: fn(v,plan,pal)

def frame_line(v,x,y,w,h,pen,width):
    v.rect(x,y,w,h,None,pen,width)
    for px in (x,x+w):
        for py in (y,y+h):
            v.circle(px,py,width*2.4,pen)

def postcard_marks(v,x,y,w,h,c,version):
    i,m,p,r,t,g,l=c
    d=min(w,h)
    # Original cancellation and a three-line message area.
    s=min(w*.3,h*.21)
    with v.frame(x+w-s*.63,y+s*.7,s/100,-7,'旅行邮戳意象'):
        v.circle(0,0,49,None,r,4.2)
        v.circle(0,0,41,None,r,1.75)
        heading(v,'江岸',0,0,59,25,r,2.5)
        for yy in (-25,25): star(v,0,yy,6,r,5)
        for n in range(3):
            with v.frame(-89,16+n*8):
                v.path('M-14 0C0 -12 14 12 28 0C42 -12 56 12 70 0',None,r,2.1)
    label(v,'POST CARD',x+w*.26,y+h*.14,w*.48,d*.055,i,1.02,3.2)
    for j in range(3):
        v.line(x,y+h*(.56+j*.157),x+w,y+h*(.56+j*.157),i,max(.16,d*.005))
    for k in range(6):
        v.rect(x+k*d*.087,y+h*.3,d*.064,d*.077,None,m,max(.16,d*.005))
    label(v,'WU HAN / '+version,x+w*.52,y+h*.967,w*.79,d*.034,m,1.12,4)

def art_A(v,plan,c,theme,w,h,b,g,product):
    i,m,p,r,t,gold,l=c
    a=w-g*2;z=h-g*2
    short=min(a,z)
    v.rect(-b,-b,w+2*b,h+2*b,p)
    if product=='card' and w/h>1.16:
        left=a*.552
        v.rect(-b,-b,g+left+b,h+2*b,l)
        v.rect(g+left,-b,a*.015,h+2*b,i)
        v.line(g+left+a*.024,-b,g+left+a*.024,h+b,m,.45)
        d=min(left*.94,z*.754)
        x=g+left*.465
        motif(v,scene,x,g+z*.385,d,plan,c)
        heading(v,theme,x,g+z*.83,left*.76,z*.122,i)
        label(v,plan['legend'],x,g+z*.939,left*.8,z*.034,i)
        postcard_marks(v,g+a*.625,g+z*.04,a*.34,z*.77,c,'A')
        ai_mark(v,g+a*.83,g+z*.944,max(2.55,z*.036),i)
    elif product=='magnet':
        v.rect(-b,-b,w+2*b,h+2*b,l)
        v.rect(-b,g+z*.728,w+2*b,h+b-(g+z*.728),i)
        if a/z>1.34:
            d=min(a*.57,z*.95)
            x=g+a*.276
            motif(v,scene,x,g+z*.5,d,plan,c)
            heading(v,theme,g+a*.775,g+z*.414,a*.4,z*.213,i)
            ai_mark(v,g+a*.77,g+z*.859,max(2.25,short*.061),p)
        else:
            d=min(a,z*.705)
            motif(v,scene,w/2,g+z*.358,d,plan,c)
            heading(v,theme,w/2,g+z*.823,a*.81,z*.126,p)
            ai_mark(v,w/2,g+z*.953,max(2.2,short*.052),p)
    else:
        # Tall card or tote: a framed poster with space around handles and seams.
        v.rect(-b,-b,w+2*b,h+2*b,p)
        border=g*.63
        frame_line(v,border,border,w-2*border,h-2*border,i,short*.004)
        d=min(a*.887,z*.705)
        cx=w/2
        label(v,'W U H A N',cx,g+z*.046,a*.505,short*.035,i,1.25,3.1)
        motif(v,scene,cx,g+z*.429,d,plan,c)
        heading(v,theme,cx,g+z*.832,a*.74,z*.102,i,2.44)
        label(v,plan['legend'],cx,g+z*.928,a*.617,z*.026,i)
        ai_mark(v,cx,g+z*.977,max(2.4,short*.022),i)
        for side in [-1,1]:
            star(v,cx+side*a*.365,g+z*.046,short*.021,r,4)
            v.line(cx+side*a*.294,g+z*.046,cx+side*a*.338,g+z*.046,i,short*.004)

def art_B(v,plan,c,theme,w,h,b,g,product):
    i,m,p,r,t,gold,l=c
    a=w-g*2;z=h-g*2;short=min(a,z)
    v.rect(-b,-b,w+2*b,h+2*b,i)
    n=plan['rhythm'] if product=='bag' else (plan['rhythm']+1 if product=='card' else 1)
    side=min(max(w/n,h/10),max(w,h))
    if product=='magnet':
        side=min(w,h)*.96
    v.define('rosette',side,lambda cell:tile(cell,plan,c))
    x0=w/2-side/2
    y0=h/2-side/2
    if product=='magnet': y0=g+z*.34-side/2
    while x0>-b: x0-=side
    while y0>-b: y0-=side
    with v.frame(label='连续花砖'):
        y=y0
        while y<h+b:
            x=x0
            while x<w+b:
                v.use('rosette',x,y,side)
                x+=side
            y+=side
    if product=='magnet':
        top=g+z*.71
        v.rect(-b,top,w+2*b,h+b-top,p)
        v.rect(-b,top,w+2*b,short*.019,r)
        heading(v,theme,w/2,g+z*.836,a*.83,z*.135,i)
        ai_mark(v,w/2,g+z*.96,max(2.2,short*.052),i)
    elif product=='card' and w/h>1.16:
        top_x=g+a*.52
        v.rect(top_x,-b,w+b-top_x,h+2*b,p)
        v.rect(top_x,-b,a*.018,h+2*b,r)
        v.line(top_x+a*.03,-b,top_x+a*.03,h+b,i,.55)
        x=g+a*.787
        label(v,'JIANG AN',x,g+z*.113,a*.27,z*.033,i)
        heading(v,theme,x,g+z*.264,a*.367,z*.119,i)
        label(v,plan['legend'],x,g+z*.395,a*.36,z*.039,r)
        for j in range(3):
            v.line(g+a*.615,g+z*(.59+j*.127),g+a*.957,g+z*(.59+j*.127),i,max(.2,short*.0033))
        ai_mark(v,x,g+z*.952,max(2.5,short*.031),i)
    else:
        pw=min(a*.78,z*.78)
        ph=min(z*.42,pw*.64)
        x=w/2;y=h/2
        v.rect(x-pw/2,y-ph/2,pw,ph,p,i,short*.013)
        frame_line(v,x-pw*.47,y-ph*.448,pw*.94,ph*.896,r,short*.005)
        label(v,'H A N K O U',x,y-ph*.277,pw*.598,ph*.072,m,1.21,2.6)
        heading(v,theme,x,y-ph*.014,pw*.72,ph*.265,i)
        label(v,plan['legend'],x,y+ph*.226,pw*.61,ph*.06,i)
        ai_mark(v,x,y+ph*.359,max(2.4,ph*.052),i)

def art_C(v,plan,c,theme,w,h,b,g,product):
    i,m,p,r,t,gold,l=c
    a=w-g*2;z=h-g*2;short=min(a,z)
    v.rect(-b,-b,w+2*b,h+2*b,r)
    if product=='card' and w/h>1.16:
        x=g+a*.306
        v.rect(g+a*.607,-b,w+b-g-a*.607,h+2*b,p)
        for k in range(19):
            v.circle(g+a*.607,((h+2*b)/18)*k-b,h*.013,p)
        d=min(z*.94,a*.55)
        motif(v,badge,x,g+z*.461,d,plan,c,theme)
        ai_mark(v,x,g+z*.962,max(2.45,short*.032),p)
        postcard_marks(v,g+a*.67,g+z*.045,a*.318,z*.73,c,'C')
        for k in range(3):
            with v.frame(g+a*.676,g+z*(.871+.039*k),a*.003,sy=z*.003):
                v.path('M0 0 C7 -4 9 -4 16 0 C23 4 25 4 32 0 C39 -4 41 -4 48 0 C55 4 57 4 64 0 C71 -4 73 -4 80 0 C87 4 89 4 96 0',None,m,2)
    elif product=='magnet':
        d=min(a*.99,z*.888)
        motif(v,badge,w/2,g+z*.449,d,plan,c,theme,True)
        ai_mark(v,w/2,g+z*.957,max(2.2,short*.052),p)
        if a/z>1.34:
            for side in [-1,1]:
                star(v,w/2+a*.414*side,g+z*.445,short*.055,gold,5)
    else:
        v.rect(-b,-b,w+2*b,h+2*b,p)
        v.rect(-b,g+z*.163,w+2*b,z*.662,r)
        for j in range(5):
            for yy in (.17,.816):
                v.line(-b,g+z*(yy+j*.011 if yy<.5 else yy-j*.011),w+b,g+z*(yy+j*.011 if yy<.5 else yy-j*.011),p,z*(.002+j*.00085))
        label(v,'J I A N G  A N',w/2,g+z*.065,a*.81,z*.051,i,1.6,2.3)
        d=min(a*.937,z*.751)
        motif(v,badge,w/2,g+z*.483,d,plan,c,theme)
        label(v,'WUHAN / TRAVEL CLUB',w/2,g+z*.909,a*.734,z*.033,i)
        ai_mark(v,w/2,g+z*.973,max(2.4,short*.021),i)

def render(data,code):
    series=code[0]
    product=list(PRODUCTS)[int(code[1])-1]
    size=data['sizes'][product]
    w,h,b,g=[size[k] for k in ('width','height','bleed','safe')]
    v=Art()
    v.designed=data['createdAt']
    c=colors(data['plan'],series)
    theme=printed_theme(data['theme'])
    with v.frame(label=code+' '+NAME[series]+' · '+PRODUCTS[product]):
        {'A':art_A,'B':art_B,'C':art_C}[series](v,data['plan'],c,theme,w,h,b,g,product)
    title='江岸印象 · '+data['theme']+' '+code+' '+NAME[series]+' '+PRODUCTS[product]+' · AI 生成'
    description=(f'版本 {VER} | '+data['message']+f' | 成品或印区 {w} × {h} mm · 单边出血 {b} mm · 安全距离 {g} mm。'
                 '原创矢量路径与题字，AI 生成，街区抽象意象，非实景复原。RGB 打样，按印厂条件校色。')
    return v,(w,h,b,title,description)
