"""Build nine matching product files and a per-piece provenance record."""
from io import BytesIO,StringIO
from zipfile import ZipFile,ZIP_DEFLATED
from hashlib import sha256
from secrets import token_hex
from planner import (clean_theme, size_contract, make_plan, now, MODEL, VER, PRODUCTS, NAME, PRESETS, PROPS)
from layout import render,printed_theme,colors
import csv
import json

CODES=[s+str(j) for s in NAME for j in (1,2,3)]
BLOCK='有来源未核实的附加素材。移除这项素材后才可导出印刷文件'
CELL={
'card':'明信片单面。横版保留手写行，竖版按图面处理',
'bag':'尺寸指帆布袋正面印区，不含提手与缝边。浅色底布整幅转印，确认工厂模板',
'magnet':'矩形冰箱贴，按直角裁切。圆角、刀线与覆膜另向工厂确认',
}

def new_design(payload,prior=None):
    if type(payload) is not dict:
        raise ValueError('请提供一条主题和规格')
    allowed={'theme','useAI','designId','sizes','unverified','variant'}
    if set(payload)-allowed:
        raise ValueError('包含未支持的生成选项')
    theme=clean_theme(payload.get('theme',prior['theme'] if prior else '黎黄陂路'))
    use_ai=payload.get('useAI',False)
    if type(use_ai) is not bool: raise ValueError('模型选项无效')
    variant=payload.get('variant',prior['variant'] if prior else 0)
    if type(variant) is not int or variant not in range(4): raise ValueError('配色选项无效')
    sizes={**(prior['sizes'] if prior else {})}
    updates=payload.get('sizes',{})
    if type(updates) is not dict:
        raise ValueError('尺寸信息无效')
    for k,d in updates.items():
        if type(d) is not dict: raise ValueError('尺寸信息无效')
        sizes[k]={**sizes.get(k,{}),**d}
    sizes=size_contract(sizes)
    unverified=payload.get('unverified', prior['unverified'] if prior else '')
    if type(unverified) is not str or len(unverified)>30 or any(ch in unverified for ch in '\r\n\x00<>'):
        raise ValueError('附加素材仅登记 30 字内的公开名称')
    if unverified and unverified.lstrip(' \t').startswith(('=', '+','-','@')):
        raise ValueError('请使用普通文字登记素材')
    if prior and theme==prior['theme'] and not use_ai:
        requested,mode,message=prior['requested'].copy(),prior['mode'],prior['message']
        since=prior['plannedAt']
    else:
        requested,mode,message=make_plan(theme,use_ai)
        since=now()
    plan=requested.copy()
    if variant:
        palettes=['松绿','赭红','靛蓝','梅紫']
        plan['palette']=palettes[(palettes.index(requested['palette'])+variant)%4]
    edits=dict(prior.get('artEdits',{})) if prior and theme==prior['theme'] and not use_ai else {}
    plan.update(edits)
    return dict(designId=token_hex(12),version=VER,theme=theme,printedTheme=printed_theme(theme),sizes=sizes,artEdits=edits,
                createdAt=now(),plannedAt=since,requested=requested,plan=plan,mode=mode,message=message,
                variant=variant,unverified=unverified.strip(),allowed=not bool(unverified.strip()))

def piece(data,code):
    if code not in CODES: raise ValueError('请选择 A1 到 C3 中的一件')
    s=code[0]
    product=list(PRODUCTS)[int(code[1])-1]
    size=data['sizes'][product]
    w,h,b,g=[size[k] for k in PROPS]
    plan=data['plan']
    basename=code+'_'+NAME[s]+'_'+PRODUCTS[product]
    units={'A':plan['art']+'、日月与飞鸟','B':plan['tile']+'几何花砖、四向拼接','C':plan['badge']+'、波边章、绶带'}[s]
    origin={'A':plan['motif']+'_scene','B':'tile','C':'badge'}[s]
    source=('illustration.py · '+origin+' / lettering.py · 自绘中英题字 / layout.py · art_'+s)
    if product=='card' and s!='B' and w/h>1.16: units+='、邮戳意象'
    return dict(id=code,series=NAME[s],product=product,productName=PRODUCTS[product],file=basename,size=size,
                widthWithBleed=round(w+2*b,1),heightWithBleed=round(h+2*b,1),
                material=units,source=source,process=CELL[product],palette=colors(plan,s),
                preview=f'/api/preview/{data["designId"]}/{code}.svg')

def public(data):
    return {**data,'items':[piece(data,code) for code in CODES]}

def provenance(data):
    buf=StringIO(newline='')
    out=csv.writer(buf)
    out.writerow(['编号','输入主题','画面题字','图案','成品或印区','图案元素','来源与可编辑模块','使用依据','AI 标识','方案来源',
                  '实际模型','模型参数或本地初案','实际成图参数','主题生成时间（北京时间）','改版时间（北京时间）',
                  '成品或印区宽 mm','成品或印区高 mm','单边出血 mm','安全距离 mm','含出血宽 mm','含出血高 mm','材料与工艺','PDF','SVG','来源核对','工具版本'])
    for code in CODES:
        m=piece(data,code)
        sz=m['size']
        out.writerow([code,data['theme'],data['printedTheme'],m['series'],m['productName'],m['material'],m['source'],
             '本工具现场自绘路径，含 AI 辅助代码。无外部图像、字库或实景复刻。仅供试样，量产前复核权属',
             'AI 生成，印在图面和元数据中',data['message'],MODEL if data['mode']=='model' else '未采用在线模型',
             json.dumps(data['requested'],ensure_ascii=False),json.dumps(data['plan'],ensure_ascii=False),data['plannedAt'],data['createdAt'],
             *[sz[k] for k in PROPS],m['widthWithBleed'],m['heightWithBleed'],m['process'],
             'PDF/'+m['file']+'.pdf','SVG/'+m['file']+'.svg',
             '仅使用内置路径' if data['allowed'] else '禁止交印，有附加来源待核',VER])
    if not data['allowed']:
        out.writerow(['待核',data['theme'],'','','',data['unverified'],'未提供来源或授权证明','已阻断印刷文件与整包导出'])
    return ('\ufeff'+buf.getvalue()).encode('utf-8')

def instructions(data):
    p=data['plan']
    lines=[
        '江岸印象 · 九款内部打样 / '+data['theme']+' / v'+VER,
        data['createdAt']+' · 北京时间',
        '本地准备，未核实赛事接单与报备。仅供内部试样，未交印。',
        '',
        '用 PDF 文件做等比试样。阅读器选择实际大小或 100%，关闭适合页面与自动缩放。请先在独立阅读器核对尺寸。',
        'PDF 以成品框 TrimBox 标记裁切。页面框 MediaBox 与出血框 BleedBox 一致。无彩色辅助线、刀线或套准标记。',
        'SVG 可在矢量编辑器内解组、调整路径和颜色。题字已手绘成路径，整幅尺寸包含出血。改动后须重查尺寸与来源。',
        '图形为 RGB 矢量。保留纸色背景。实物色差、承印材料、切边和最小线宽须先交印厂打样确认。未做 CMYK 转换或 PDF/X 认证。',
        '三种规格均为建议值，单位毫米。单边出血指裁切线外延伸的底色或图案，安全距离从裁切线向内量。',
        *[m for m in CELL.values()],
        '',
    ]
    for k,name in PRODUCTS.items():
        w,h,b,g=[data['sizes'][k][x] for x in PROPS]
        lines.append(f'{name}  {w} × {h}  |  单边出血 {b}  |  含出血 {w+2*b:g} × {h+2*b:g}  |  安全距离 {g}')
    lines += ['',data['message'],f'{p["art"]} · {p["palette"]} · {p["light"]} · {p["tile"]} · {p["badge"]} · 袋面横排参考 {p["rhythm"]} 砖',
              '图面题字为「'+data['printedTheme']+'」。画面使用街区抽象意象，不对应任何真实建筑的实测立面。公开地名仅用来确定主题。',
              '全部画面标有“AI 生成”。图形和字形均由本工具自绘矢量路径组成，无外部照片、图案、字体文件或赛事图片模型。',
              '按编号查看素材来源表。文件校验表含各文件 SHA-256。以上范围不涉及实物生产或商业授权。']
    return ('\n'.join(lines)+'\n').encode()

def files(data):
    if not data['allowed']: raise PermissionError(BLOCK)
    for code in CODES:
        v,args=render(data,code)
        name=piece(data,code)['file']
        yield 'PDF/'+name+'.pdf',v.pdf(*args)
        yield 'SVG/'+name+'.svg',v.svg(*args)
    yield '素材来源表.csv',provenance(data)
    yield '打样说明.txt',instructions(data)

def bundle(data):
    buf=BytesIO()
    with ZipFile(buf,'w',ZIP_DEFLATED) as z:
        checks=[]
        for name,raw in files(data):
            z.writestr(name,raw)
            checks.append(sha256(raw).hexdigest()+'  '+name)
        z.writestr('SHA256SUMS.txt','\n'.join(checks)+'\n')
    return buf.getvalue()

def export(data,fmt,item):
    if fmt=='csv':
        return provenance(data),'text/csv; charset=utf-8',data['theme']+'_素材来源表.csv'
    if not data['allowed']: raise PermissionError(BLOCK)
    if fmt=='zip':
        return bundle(data),'application/zip',data['theme']+'_九款打样.zip'
    if fmt not in ('pdf','svg'): raise ValueError('不支持此文件格式')
    m=piece(data,item)
    v,args=render(data,item)
    body=v.pdf(*args) if fmt=='pdf' else v.svg(*args)
    mime='application/pdf' if fmt=='pdf' else 'image/svg+xml'
    return body,mime,data['theme']+'_'+m['file']+'.'+fmt
