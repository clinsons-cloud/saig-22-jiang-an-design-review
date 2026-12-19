"""Original decorative fragments, unrelated to any measured or photographed facade."""
from math import pi,cos,sin
from lettering import heading,arch,label

# Deep ink, medium, paper, vermilion, sky, gold, light accent.
COLORS={
'松绿':('#103F42','#35867C','#FFF4DA','#D74C31','#BED7C3','#F3AF42','#E6DBAC'),
'赭红':('#432E36','#A74C39','#FFF0D4','#D9542E','#E5BA91','#EEAE47','#D0CEAE'),
'靛蓝':('#102E4F','#337497','#FFF3DF','#DA503B','#B5D6DA','#F0BC53','#CEDFC6'),
'梅紫':('#40273E','#8B4966','#FFF0D6','#CE483F','#D8BCCA','#F3AE50','#E4C997'),
}
TILES={
'松绿':('#153958','#267994','#FBF1D9','#D56034','#98B8BC','#E2A644','#DACAA7'),
'赭红':('#462B2E','#AF3929','#F9E4C1','#176360','#DC8160','#E9A742','#E6B287'),
'靛蓝':('#11363B','#157265','#F9EED0','#DF6731','#84AAA2','#E6AA38','#ECC599'),
'梅紫':('#402236','#823B59','#F9EACA','#B54932','#D5A6A5','#E7AB57','#E7BA9E'),
}
def star(v,x,y,r,c,n=4,inner=.4,angle=0):
    v.poly([(x+r*(1 if i%2==0 else inner)*sin(angle+i*pi/n),
             y-r*(1 if i%2==0 else inner)*cos(angle+i*pi/n)) for i in range(n*2)],c)

def bird(v,x,y,s,c):
    with v.frame(x,y,s):
        v.path('M-6 -1C-4 -2 -1 -1 0 1 C1 -2 3 -3 5 -3 C2 -2 1 0 0 3 C-1 1 -3 -1 -6 -1Z',c)

def leaf(v,x,y,s,a,c,ivory):
    with v.frame(x,y,s,a):
        v.path('M0 0 C-5 -4 -4 -11 1 -17 C5 -10 6 -4 0 0Z',c)
        v.path('M0 0 C1 -5 1 -9 1 -12',None,ivory,.65)

def lamp(v,x,y,s,ink,paper,gold):
    with v.frame(x,y,s,label='街灯'):
        v.path('M-3 0L-2 -5 -1.2 -6 -1.2 -9 -.7 -10 -.7 -35 -2 -36 -2 -38 2 -38 2 -36 .7 -35 .7 -10 1.2 -9 1.2 -6 2 -5 3 0Z',ink)
        v.path('M-3 -38L-5 -48 5 -48 3 -38Z',gold,ink,1.25)
        v.path('M-6 -48L-2 -51 -1 -53 1 -53 2 -51 6 -48Z',ink)
        v.circle(0,-54,1.2,ink)
        v.path('M-2 -47L-1 -39M2 -47L1 -39',None,ink,.8)
        v.line(-1.7,-5,1.7,-5,paper,.65)
        v.line(-.3,-33,-.3,-13,paper,.38)

def window(v,x,y,s,colors,split=False):
    i,m,p,r,t,g,l=colors
    with v.frame(x,y,s,label='拱窗意象'):
        v.path('M-10 18L-10 -3C-10 -17 10 -17 10 -3L10 18Z',p,i,1.2)
        v.path('M-7.5 17L-7.5 -3C-7.5 -13 7.5 -13 7.5 -3L7.5 17Z',m,i,.85)
        v.path('M-6 16L-6 -1 6 -1 6 16Z',t)
        v.path('M-6 16L-6 5 6 0 6 4Z',p)
        v.path('M-7 -2L7 -2M0 -10L0 17M-7 6L7 6M0 -2L-5 -8M0 -2L5 -8',None,i,1.1)
        if split:
            v.path('M-7 9L7 9M-4 -2L-4 16M4 -2L4 16',None,i,.65)
        v.rect(-11.2,17,22.4,2,p,i,.9)
        v.rect(-3,-14,6,2.8,g,i,.8)

def branches(v,i,m,p,g):
    v.path('M9 25C23 23 27 18 32 10M16 22C20 26 23 30 34 32M25 19C32 20 37 20 46 15',None,i,1.8)
    for n,(x,y,s,a) in enumerate([(14,24,.88,175),(17,23,.95,133),(21,21,.8,6),(26,18,.7,-35),
                (30,14,.77,35),(23,28,.66,176),(29,31,.8,145),(32,31,.79,100),(35,20,.8,123),(40,18,.7,63)]):
        leaf(v,x,y,s,a,[i,m,i,m,g][n%5],p)
    for x,y in [(27,23),(34,15),(37,10)]: v.circle(x,y,1.1,g)

def sky(v,plan,pal,position):
    i,m,p,r,t,g,l=pal
    x,y=position
    c={'斜阳':r,'清晨':g,'明月':p}[plan['light']]
    if plan['light']=='明月':
        for (xx,yy,s) in [(17,39,2.2),(60,11,1.8),(86,40,1.8),(39,28,1.5),(71,19,2)]: star(v,xx,yy,s,p)
    else:
        for j in range(18):
            a=pi*j/9
            v.line(x+cos(a)*15,y+sin(a)*15,x+cos(a)*(18+j%2*2),y+sin(a)*(18+j%2*2),c,.45)
    v.circle(x,y,13.1,c)
    for xx,yy,s in [(x-16,y+4,.85),(x+13,y+9,.7)]:
        with v.frame(xx,yy,s):
            v.path('M-11 1C-10 -1 -8 -2 -6 -1C-5 -5 1 -5 2 -1C4 -3 7 -2 8 0L12 1Z',p)
            v.line(-4,2.8,6,2.8,p,.8)

def road_scene(v,plan,c):
    i,m,p,r,t,g,l=c
    sky(v,plan,c,(58,30))
    v.path('M9 76L9 48 24 44 24 39 30 39 30 58 44 56 44 49 51 49 51 66 66 63 66 77Z',l)
    v.path('M9 78L9 57 18 51 32 54 37 53 46 62 53 61 64 72 64 79Z',m)
    v.path('M8 76L91 70 94 94 7 94Z',p,i,1)
    for j in range(6):
        v.line(48,73,14+j*13,93,i,.55)
    for j in [74.4,76.7,80.3,85,91]:
        v.line(9,j+1.1,89,j-1.1,i,.6)
    # A single invented fragment rather than a historic building.
    v.path('M59 47L88 31 88 87 59 76Z',g,i,1)
    v.path('M57 48L90 29 90 34 57 51Z',p,i,.9)
    v.path('M59 53L90 38 90 43 59 56Z',r,i,.7)
    v.path('M74 43L89 36 89 85 74 80Z',r,i,1)
    for n in range(8):
        v.line(75,46+n*4,88,41+n*5,p,.4)
    window(v,68,63,.56,c)
    window(v,82,59,.88,c)
    v.path('M56 77L91 89 91 94 56 80Z',i)
    v.line(58,78,91,90,p,.75)
    lamp(v,29,85,.79,i,p,g)
    v.path('M10 66C14 74 26 73 23 79C15 78 10 85 10 85Z',i)
    for z,(x,y,s,a) in enumerate([(11,92,1.3,12),(17,91,1.15,47),(20,92,.8,67),(90,92,1.5,-14),(88,94,1,-50)]):
        leaf(v,x,y,s,a,[m,i,m,i,m][z],p)
    branches(v,i,m,p,g)
    bird(v,45,40,.9,i);bird(v,51,44,.67,i)

def brick_scene(v,plan,c):
    i,m,p,r,t,g,l=c
    sky(v,plan,c,(68,33))
    # Freestanding arch, brick joints and a floral fanlight.
    v.path('M9 94L9 40C9 7 55 7 55 40L55 94Z',r,i,1.6)
    v.path('M15 90L15 40C15 16 49 16 49 40L49 90Z',p,i,1.2)
    v.path('M18 90L18 40C18 20 46 20 46 40L46 90Z',i)
    v.path('M20 88L20 40C20 22 44 22 44 40L44 88Z',m)
    v.path('M20 52L43 32 44 44 20 68Z',t)
    for j in range(11):
        a=pi+j*pi/10
        v.line(32+cos(a)*17.5,40+sin(a)*18,32+cos(a)*22.8,40+sin(a)*24,p,.72)
    for j in range(7):
        a=pi+j*pi/6
        v.line(32,43,32+cos(a)*13,42+sin(a)*14,p,.95)
    v.circle(32,43,4,g,i,.9)
    for j in range(9):
        y=44+5.4*j
        for x in (9.4,49.4): v.line(x,y,x+5,y,p,.6)
    for x in (26,32,38): v.line(x,44,x,88,p,1.35 if x==32 else .8)
    for y in (44,56,69,82): v.line(18,y,46,y,p,1)
    v.rect(27.8,13.5,8.4,10.2,g,i,1)
    v.rect(8,41,9,4,p,i,.8)
    v.rect(47,41,9,4,p,i,.8)
    v.path('M55 94L55 75 91 64 91 94Z',p,i,1)
    for y in (77,81,85,90): v.line(56,y,90,y-(92-y)*.5,i,.8)
    lamp(v,73,84,.69,i,p,g)
    for z in range(6):
        leaf(v,64,92,.72+z*.07,-55+z*17,[i,m][z%2],p)
    bird(v,61,25,.8,i);bird(v,68,20,.53,i)
    for z in range(4):
        leaf(v,89,56,.95+z*.08,-70+z*25,[i,m][z%2],p)
    v.rect(8,87,47,6,p,i,1.1);v.line(9,90,55,90,i,.7)

def river_scene(v,plan,c):
    i,m,p,r,t,g,l=c
    sky(v,plan,c,(42,31))
    v.path('M8 58L20 52 29 54 41 51 58 55 71 50 90 56 90 64 8 64Z',m)
    v.rect(8,59,83,33,p)
    v.rect(8,70,83,9,t)
    for j in range(9):
        x=11+(j*27)%57
        v.line(x,61+2.2*j,x+11,61+2.2*j,[m,i][j%2],.85)
    for x,y,s in [(63,65,1),(33,70,.52)]:
        with v.frame(x,y,s):
            v.path('M-13 -1L15 -1 10 3 -9 3Z',i)
            v.line(0,-2,0,-32,i,1)
            v.path('M-1 -29L-1 -4 -11 -4Z',p,i,.8)
            v.path('M2 -25L2 -4 12 -4Z',g,i,.8)
    for x in range(11,91,10):
        v.rect(x,80,2.2,12,i)
        v.circle(x+1,79,1.8,i)
    v.line(9,81,91,81,i,1.6)
    v.line(9,86,91,86,i,.64)
    lamp(v,22,91,.78,i,p,g)
    bird(v,37,43,.9,i);bird(v,44,40,.71,i);bird(v,50,44,.48,i)

def scene(v,plan,c):
    i,m,p,r,t,g,l=c
    v.path('M7 94L7 46 C7 -9 93 -9 93 46L93 94Z',t,i,1.6)
    # A thin inset keyline encloses the line drawing.
    v.path('M10 91L10 46 C10 -5 90 -5 90 46L90 91Z',None,p,.8)
    {'road':road_scene,'brick':brick_scene,'river':river_scene}[plan['motif']](v,plan,c)
    v.path('M7 44L7 94 93 94 93 44',None,i,1.55)
    v.rect(4,93,92,3.7,i)
    v.line(8,94.6,92,94.6,p,.57)
    v.circle(5,95,2,i);v.circle(95,95,2,i)

def tile(v,plan,c):
    i,m,p,r,t,g,l=c
    v.rect(-.15,-.15,100.3,100.3,i)
    v.poly([(50,0),(100,50),(50,100),(0,50)],m,p,1.25)
    for j in range(4):
        with v.frame(50,50,1,j*90):
            v.path('M-50 -49 L-13 -49 -50 -13Z',m)
            v.path('M-50 -24 C-37 -24 -24 -37 -24 -50',None,p,2.2)
            v.path('M-50 -28 C-38 -28 -28 -38 -28 -50 L-50 -50Z',r)
            v.path('M-50 -32L-44 -43 -32 -50 -50 -50Z',g)
            v.circle(-47,-47,2.5,p)
            v.path('M-12 -49L0 -37 12 -49Z',p)
            v.path('M-6 -50L0 -44 6 -50Z',g)
            if plan['tile']=='海棠':
                v.path('M0 0C-8 -5 -24 -15 -14 -27C-11 -30 -5 -28 -5 -34C0 -34 5 -34 5 -34C5 -28 11 -30 14 -27C24 -15 8 -5 0 0Z',p,i,1.65)
                v.path('M0 -7 C-2 -10 -11 -17 -9 -22 C-6 -26 -2 -22 0 -30 C2 -22 6 -26 9 -22 C11 -17 2 -10 0 -7Z',r)
                v.path('M0 -7L-2 -17 0 -24 2 -17Z',g)
            elif plan['tile']=='菱花':
                v.path('M0 -38L15 -23 7 -15 7 -8 0 0 -7 -8 -7 -15 -15 -23Z',p,i,1.8)
                v.path('M0 -32L9 -23 0 -13 -9 -23Z',r)
                v.path('M0 -28L4 -23 0 -18 -4 -23Z',g)
                v.circle(0,-9,2.3,m)
            else:
                v.path('M0 0C-39 -39 23 -44 13 -16C9 -7 0 -3 0 0Z',p,i,1.8)
                v.path('M0 -8C-24 -32 12 -38 8 -19C5 -12 2 -12 0 -8Z',r)
                v.circle(0,-21,4,g)
            v.path('M-8 -8L-20 -15 -24 -24 -15 -20Z',g,i,1.5)
            v.circle(-27,-27,2.1,p)
            v.path('M-47 -9L-47 -17 -39 -17Z',p)
            v.path('M-9 -47L-17 -47 -17 -39Z',p)
    v.circle(50,50,9.3,i,p,1.8)
    star(v,50,50,6.8,g,8,.68)
    v.circle(50,50,2,r)

def ferry(v,c):
    i,m,p,r,t,g,l=c
    v.circle(50,39,11.8,g)
    for j in range(11):
        theta=pi+pi*j/10
        v.line(50+14*cos(theta),39+14*sin(theta),50+17*cos(theta),39+17*sin(theta),g,.82)
    v.path('M24 50 L64 50 76 46 70 55 31 55Z',i)
    v.path('M31 42L67 42 68 49 30 49Z',p,i,1.4)
    v.path('M36 36L62 36 63 42 35 42Z',p,i,1.15)
    v.rect(43,31,5,5,r,i,.8)
    v.line(56,36,56,26,i,1)
    v.path('M56 26L63 28 56 30Z',r)
    for j in range(7): v.rect(33+j*4.7,44,3.2,3,m)
    for j in range(5): v.rect(38+j*4.6,38,2.8,2.6,i)
    v.line(29,51.4,64,51.4,r,1)
    v.line(30,57,72,57,m,1.3)
    v.line(36,60,63,60,i,1.2)
    bird(v,26,39,.61,i);bird(v,69,35,.62,i)

def bike(v,c):
    i,m,p,r,t,g,l=c
    v.circle(52,40,16.6,g)
    for x in (34,66):
        v.circle(x,50,10.6,p,i,1.95)
        v.circle(x,50,8.2,None,m,.75)
        for n in range(5):
            a=pi*n/5
            v.line(x-8*cos(a),50-8*sin(a),x+8*cos(a),50+8*sin(a),m,.55)
        v.circle(x,50,1.6,i)
    v.path('M34 50L43 35 50 50 34 50 M43 35L61 35 50 50M66 50L59 28 65 27 M43 35L41 30',None,r,2.3)
    v.path('M37 29L47 29M58 28L65 27M46 53L52 47',None,i,1.85)
    v.path('M63 34L74 33 72 39 65 39Z',p,i,1.15)
    v.circle(50,50,2.65,i)
    v.line(27,61.8,73,61.8,i,.75)
    bird(v,29,35,.69,i);bird(v,36,26,.4,i)

def kite(v,c):
    i,m,p,r,t,g,l=c
    v.circle(45,44,16.2,g)
    v.path('M54 23L73 31 62 53 44 39Z',r,i,1.4)
    v.path('M54 23L62 53 44 39Z',m)
    v.path('M54 23L62 53M44 39L73 31',None,p,1)
    v.path('M62 53C49 70 40 42 27 58',None,i,1.5)
    v.path('M49 52L48 61 57 55Z M34 51L38 58 42 52Z',r)
    bird(v,34,34,.7,i);bird(v,28,41,.6,i)
    star(v,69,49,3,m)

def badge(v,plan,c,theme,small=False):
    i,m,p,r,t,g,l=c
    v.circle(50,50,47,i)
    for j in range(36):
        a=j*pi/18
        v.circle(50+46*cos(a),50+46*sin(a),3.5,i)
    v.circle(50,50,45,None,p,1.35)
    v.circle(50,50,35,p)
    v.circle(50,50,32.9,None,r,1.15)
    arch(v,'JIANG AN' if small else 'WUHAN  JIANG AN',50,50,40,122,5.4,p,1.35)
    arch(v,('WUHAN' if small else ('HAN KOU' if not plan['legend'].startswith('JIANG AN ') else 'JA '+plan['legend'][-4:])),50,50,40,58 if small else 70,5.05,p,1.25,True)
    for x in [10,90]:
        star(v,x,50,3.75,g,5,.5)
        for y in [42,58]:v.circle(x+(1 if x==10 else -1),y,.75,p)
    {'渡轮':ferry,'单车':bike,'风筝':kite}[plan['badge']](v,c)
    v.path('M11 64L32 64 32 78 11 78 14 71ZM89 64L68 64 68 78 89 78 86 71Z',r,i,1.1)
    v.path('M20 72L20 79 28 74ZM80 72L80 79 72 74Z',i)
    v.rect(20,62.7,60,13.9,r,i,1.1,1)
    heading(v,theme,50,69.9,48.5,9.9,p,2.28)
