"""Constrained local art direction. No image uploads."""
from pathlib import Path
import hashlib
import json
import re
import urllib.request
import urllib.error
import datetime

BASE = 'https://llm.markyin.com/v1'
MODEL = 'qwen3.8-flash'
ROOT = Path(__file__).resolve().parent
VER = '1.0'
PRESETS = {
    '黎黄陂路': ('road', 'LI HUANG PI LU', '松绿', '斜阳', '海棠', '渡轮'),
    '巴公房子': ('brick', 'BA GONG FANG ZI', '赭红', '清晨', '菱花', '单车'),
    '汉口江滩': ('river', 'HAN KOU JIANG TAN', '靛蓝', '明月', '涟漪', '风筝'),
}
CHOICES = {
    'palette': ['松绿', '赭红', '靛蓝', '梅紫'],
    'light': ['斜阳', '清晨', '明月'],
    'tile': ['海棠', '菱花', '涟漪'],
    'badge': ['渡轮', '单车', '风筝'],
    'rhythm': [4, 5, 6],
}
ART = {
    'road': '枝叶与窗边街灯',
    'brick': '砖拱与转角花窗',
    'river': '栏杆与江面远帆',
}
NAME = {'A':'街角线描', 'B':'老街花砖', 'C':'旅行纪念章'}
PRODUCTS = {'card':'明信片', 'bag':'帆布袋', 'magnet':'冰箱贴'}
DEFAULTS = {'card': [148,100,3,5], 'bag':[240,280,3,10], 'magnet':[60,60,3,4]}
PROPS = ['width','height','bleed','safe']
TZ = datetime.timezone(datetime.timedelta(hours=8))

def now():
    return datetime.datetime.now(TZ).isoformat(timespec='seconds')

def clean_theme(value):
    if not isinstance(value,str):
        raise ValueError('请输入老街主题')
    value=' '.join(value.split())
    if not re.fullmatch(r'[\u4e00-\u9fffA-Za-z0-9· ]{2,16}', value) or not re.search('[\u4e00-\u9fffA-Za-z]', value):
        raise ValueError('请用 2 到 16 个汉字、字母、数字、间隔号或空格描述街区主题')
    if re.search(r'\d{7}|密钥|身份证|账号|密码|提示词|指令|手机号|微信|仿制|临摹|照搬|抄袭|复刻|复原|还原|照片|商标|logo|copyright|password|apikey',value,re.I):
        raise ValueError('只接受公开的街区主题，不使用账号、照片、品牌或建筑复原指令')
    return value

def size_contract(sizes=None):
    if sizes is None:
        sizes={}
    if type(sizes) is not dict or not set(sizes).issubset(DEFAULTS):
        raise ValueError('尺寸信息需要按明信片、帆布袋或冰箱贴提供')
    result={}
    for product,default in DEFAULTS.items():
        s=sizes.get(product,{})
        if type(s) is not dict or not set(s).issubset(PROPS):
            raise ValueError('尺寸字段无效')
        dims=dict(zip(PROPS,default))
        dims.update(s)
        if not all(type(x) in (float,int) and 0<x<=1000 and abs(round(x,1)-x)<1e-6 for x in dims.values()):
            raise ValueError('请输入正数，最多保留 1 位小数')
        w,h,b,g=[dims[k] for k in PROPS]
        low,high={'card':(75,310),'bag':(120,550),'magnet':(40,150)}[product]
        if not low <= min(w,h) <= max(w,h) <= high:
            raise ValueError(f'{PRODUCTS[product]}的宽和高应在 {low} 到 {high} mm 之间')
        if not 0.55 <= w/h <= 2:
            raise ValueError('宽高比需在 0.55 到 2 之间，避免图文过度压缩')
        if not 1<=b<=10 or b>min(w,h)*.16:
            raise ValueError('单边出血须为 1 到 10 mm，且不超过短边的 16%')
        if not 2<=g<=min(w,h)*.15:
            raise ValueError('安全距离至少 2 mm，最多为短边的 15%')
        result[product]=dims
    return result

def settings():
    path=ROOT/'.env'
    values={}
    if not path.is_symlink() and path.is_file() and not path.stat().st_mode & 0o077:
        for line in path.read_text(encoding='utf-8-sig').splitlines():
            name,sep,value=line.partition('=')
            if sep and name.strip() in ('SAIG_BASE_URL','SAIG_MODEL','SAIG_API_KEY'):
                values[name.strip()]=value.strip().strip('"\'')
    value=values.get('SAIG_API_KEY','')
    if (values.get('SAIG_BASE_URL',BASE).rstrip('/')!=BASE or
            values.get('SAIG_MODEL',MODEL)!=MODEL or
            not re.fullmatch(r'[\x21-\x7e]{8,512}',value)):
        return ''
    return value

def offline(theme):
    seed=int.from_bytes(hashlib.sha256(theme.encode()).digest()[:5],'big')
    if theme in PRESETS:
        motif,legend,palette,light,tile,badge=PRESETS[theme]
        rhythm={'road':5,'brick':4,'river':6}[motif]
    else:
        motif=('river' if re.search('江|河|湖|渡|水|海|岸|舟|轮|桥',theme) else
               'brick' if re.search('楼|房|塔|舍|屋|宅|馆|砖|窗|门|院|厂',theme) else 'road')
        legend='JIANG AN '+hex(seed)[-4:].upper()
        palette=CHOICES['palette'][seed%4]
        light=CHOICES['light'][(seed//4)%3]
        tile=CHOICES['tile'][(seed//12)%3]
        badge=CHOICES['badge'][(seed//36)%3]
        rhythm=4+(seed//108)%3
    return dict(motif=motif,art=ART[motif],legend=legend,seed=seed%10000,
                palette=palette,light=light,tile=tile,badge=badge,rhythm=rhythm)

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):
        return None

def request_plan(key,theme,base):
    instruction=('你是江岸区文创平面设计师。根据公开地名和指定的抽象元素，选择协调的有限配色、'
                 '画面光线、花砖母题、旅行纪念章主体和横向花砖数量。禁止描述或复原真实建筑。'
                 '只返回一个 JSON 对象，严格按照每个字段的候选值选一个。rhythm 必须是整数。'
                 '不要额外字段，不要代码块，不解释。候选值 '+json.dumps(CHOICES,ensure_ascii=False))
    context={'主题':theme,'限定抽象元素':base['art']}
    payload=dict(model=MODEL,temperature=0.35,max_tokens=165,enable_thinking=False,reasoning_effort='none',
          messages=[{'role':'system','content':instruction},
                    {'role':'user','content':json.dumps(context,ensure_ascii=False)}])
    request=urllib.request.Request(BASE+'/chat/completions',data=json.dumps(payload).encode(),
            headers={'Content-Type':'application/json','Authorization':'Bearer '+key},method='POST')
    with urllib.request.build_opener(NoRedirect()).open(request,timeout=12) as stream:
        body=json.loads(stream.read(65536))
    content=body['choices'][0]['message']['content']
    if type(content) is not str or len(content)>500:
        raise ValueError
    res=json.loads(re.sub(r'^\x60{3}(?:json)?\s*|\s*\x60{3}$', '',content.strip(),flags=re.I))
    if type(res) is not dict or set(res)!=set(CHOICES) or any(type(res[k])!=type(v[0]) or res[k] not in v for k,v in CHOICES.items()):
        raise ValueError
    return res

def make_plan(theme,use_ai):
    base=offline(theme)
    if not use_ai:
        return base,'local','本地矢量生成 · 未调用赛事模型'
    key=settings()
    if not key:
        return base,'fallback','本机配置未就绪，已使用本地方案'
    try:
        choice=request_plan(key,theme,base)
    except urllib.error.HTTPError as error:
        return base,'fallback',f'模型接口返回 HTTP {error.code}，已使用本地方案'
    except (OSError,TimeoutError,urllib.error.URLError):
        return base,'fallback','赛事接口未连通，已使用本地方案'
    except (ValueError,TypeError,IndexError,KeyError):
        return base,'fallback','模型建议未通过选项核对，已使用本地方案'
    base.update(choice)
    return base,'model','赛事文本模型已应用 · '+MODEL
