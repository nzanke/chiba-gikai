"""会期ごとに議案・発議案・請願を集めて data/sessions/ に置く。 python scripts/collect.py [新しい方から何会期ぶん取り直すか]"""
import sys,io,json,datetime
import pdfplumber
from fetch import *
ROOT=Path(__file__).resolve().parent.parent
Z=str.maketrans('０１２３４５６７８９（）','0123456789()')
sq=lambda s:re.sub(r'\s','',s or '')
jd=lambda t:(lambda m:f'{2018+int(m[1])}-{int(m[2]):02}-{int(m[3]):02}' if m else '')(re.search(r'令和(\d+)年(\d+)月(\d+)日',sq(t).translate(Z)))
def nums(s):
    """「第10号から第21号まで」「第１項、第２項」などを番号の並びにする"""
    s=sq(s).translate(Z).replace('～','~'); out=[]
    for m in re.finditer(r'(\d+)(?:号|項)?(?:(?:から|ないし|~)第?(\d+)(?:号|項)?)?',s): out+=range(int(m[1]),int(m[2] or m[1])+1)
    return out
def rows(h): return [re.findall(r'<t[hd].*?</t[hd]>',tr,re.S) for tr in re.findall(r'<tr.*?</tr>',h,re.S)]
def pdfrows(b):
    with pdfplumber.open(io.BytesIO(b)) as p:
        for pg in p.pages:
            for t in pg.extract_tables():
                for r in t: yield [sq(c) for c in r]
def label(s):
    s=s.replace('(','（').replace(')','）')
    if '議' in s and '藤' in s: return '加藤（裕）議員'  # 縦書きの読み順が崩れる列
    return s
MARK={}
def sanpi(b):
    """賛否一覧表。戻り値は（会派の並び, [(番号欄, 件名, {会派:印})]）"""
    P=[];R=[]
    for r in pdfrows(b):
        i=next((i for i,c in enumerate(r) if c=='自民党'),None)
        if i is not None: P=[label(c) for c in r[i:]]; at=i; continue
        if not P or not re.search(r'\d',r[0].translate(Z)): continue
        assert len(r)-at==len(P),r
        m={p:c for p,c in zip(P,r[at:]) if c}
        for c in m.values(): MARK[c]=MARK.get(c,0)+1
        R.append((r[0].translate(Z),r[1] if at>1 else '',m,r[2:at]))
    return P,R
COM=['総務防災','総合企画企業','健康福祉','環境生活警察','商工労働','農林水産','県土整備','文教','議会運営','決算審査','予算']
coms=lambda s:[c for c in COM if c in sq(s)]
def committee(u):
    b=get(u)
    if not b: return None
    h=main_html(b); t=text(h); n=next((c for c in COM if c+'常任委員会' in t),'')
    m=re.search(r'日時(.{5,120}?)場所',t); d=re.findall(r'(?:令和\d+年)?\d+月\d+日',sq(m[1]).translate(Z)) if m else []
    y=jd(m[1])[:4] if m else ''
    ds=[]
    for x in d:
        q=re.search(r'(\d+)月(\d+)日',x); ds.append(f'{y}-{int(q[1]):02}-{int(q[2]):02}')
    res={};kind='議'
    for r in rows(h):
        c=[text(x) for x in r]
        if not c: continue
        if '受理' in sq(c[0]): kind='請'
        elif re.match('発議案',sq(c[0])): kind='発'
        elif '議案番号' in sq(c[0]): kind='議'
        g=re.search(r'\d+',c[0].translate(Z))
        if g and len(c)>=3: res[kind+g[0]]=c[2]
    return dict(n=n,d=ds,u=B+urllib.parse.urlparse(u).path,r=res,q=len(re.findall(r'Q[:：]',h)))
CLEAN=lambda t:re.sub(r'\s*（PDF.*$','',re.sub(r'\s*本PDFには.*$','',t)).strip()
def one(s):
    ix=main_html(get(s['u'],fresh=s.get('fresh'))); L=links(ix)
    base=B+s['u'].rsplit('/',1)[0]
    F=lambda p,ext='':next((a for t,a in L if re.search(p,t) and a.endswith(ext) and '/gaiyou/' in a),None)
    G=lambda p,ext='':(lambda a:a and get(a,fresh=s.get('fresh')))(F(p,ext))
    I={};order=[]
    def add(kd,no,t,st,d,**k):
        key=f'{kd}{no}'
        if key in I: I[key].update({a:b for a,b in dict(st=st,d=d,**k).items() if b}); return
        I[key]=dict(k=key,kd=kd,no=no,t=t,st=sq(st),d=d,**k)
    for r in rows(main_html(G('^議案(一覧)?$','.html'))):
        c=[text(x) for x in r]
        m=re.search(r'^(発?議案|諮問)第?(\d+)号',sq(c[0]).translate(Z)) if len(c)>=4 else None
        if m: add({'議案':'議','諮問':'諮','発議案':'発'}[m[1]],int(m[2]),re.sub(r' (?=[^ ])','',c[1]),c[2],jd(c[3]))
        elif len(c)==3 and '認定' in c[0]+c[1]: print('  決算',c)
    b=G('^発議(案)?$','.html')
    for r in rows(main_html(b)) if b else []:
        c=[text(x) for x in r]; m=re.search(r'発議案第?(\d+)号',sq(c[0]).translate(Z)) if len(c)>=4 else None
        if m: add('発',int(m[1]),re.sub(r' ','',c[1]),c[2],jd(c[3]))
    end=max((x['d'] for x in I.values()),default='')
    b=G('^請願$','.html')
    for r in rows(main_html(b)) if b else []:
        c=[text(x) for x in r]
        if len(c)<5 or not re.match(r'\d+',c[0].translate(Z)): continue
        a=links(r[1]); add('請',int(re.match(r'\d+',c[0].translate(Z))[0]),CLEAN(c[1]),c[3],end,cm=coms(c[2]),pdf=urllib.parse.urljoin(B,a[0][1]) if a else '')
    # 賛否。議案は「反対した会派」、発議案と請願は「賛成した会派」が表に載る
    parties=[];miss=[]
    for kd,p in (('議','議案賛否'),('発','発議案賛否'),('請','請願賛否')):
        a=next((x for t,x in L if re.search(r'^[（(]'+p,t)),None); b=a and get(a,fresh=s.get('fresh'))
        if not b: continue
        P,R=sanpi(b)
        if len(P)>len(parties): parties=P
        for no,t,m,x in R:
            if kd=='請':
                nm=re.findall(r'第(\d+)号((?:第\d+項|、(?!第\d+号)|ないし|から|及び)*)',no) or [(re.search(r'\d+',no)[0],'')]
            else: nm=[(re.search(r'\d+',no)[0],'')]
            for n,sub in nm:
                key=kd+n
                if kd=='議' and key not in I and '諮'+n in I: key='諮'+n
                if '発議' in no: key='発'+n
                if '諮問' in no: key='諮'+n
                if key not in I: miss.append((kd,no,t));continue
                v=dict(w='n' if kd=='議' else 'y',p=[z for z in P if z in m],u=urllib.parse.urljoin(B,a))
                if kd=='議': v['a']=bool(x and x[0])
                if sub: v['s']=re.sub('^、|、$','',sub)
                I[key].setdefault('v',[]).append(v)
    # 発議案の提出者
    b=G('^発議案取扱状況','.pdf'); at=None
    for r in pdfrows(b) if b else []:
        if '番号' in r[0]: H=r; continue
        if re.fullmatch(r'\d+',r[0].translate(Z)) and '発'+r[0].translate(Z) in I:
            x=I['発'+r[0].translate(Z)]; h=dict(zip(H,r)); x['by']=h.get('提出者') or (h.get('発議者') if not coms(h.get('発議者','')) else '') or ''
            x['cm']=coms(h.get('送付先','')) or x.get('cm',[])
            if h.get('あて先'): x['to']=h['あて先']
    C=[c for c in (committee(a) for t,a in L if 'sinsakekka/' in a) if c]
    for c in C:
        for k,r in c.pop('r').items():
            if k in I: I[k].setdefault('c',[]).append([c['n'],r])
            elif '諮'+k[1:] in I and k[0]=='議': pass
            else: miss.append(('委',c['n'],k))
    names={}
    b=G('^会派等略称','.pdf')
    if b:
        with pdfplumber.open(io.BytesIO(b)) as p: names=[l for pg in p.pages for l in (pg.extract_text() or '').split('\n')]
    kb=G('^会期日程','.html'); days=[]
    if kb:
        for r in rows(main_html(kb)):
            c=[sq(text(x)).translate(Z) for x in r]
            if len(c)>=6 and re.search(r'\d',c[1]) and re.search(r'\d',c[2]): days.append([int(re.search(r'\d+',c[1])[0]),int(re.search(r'\d+',c[2])[0]),c[4],c[5]])
    y=2018+s['y']
    iso=lambda d:f"{y-1 if d[0]>s['m']+6 else y}-{d[0]:02}-{d[1]:02}"
    op=next((iso(d) for d in days if '開会' in d[2] and '閉会' not in d[2] or d[2].startswith('(1)開会')),iso(days[0]) if days else '')
    print(f"令和{s['y']}年{s['m']}月{s['k']}",op,end,{a:sum(x['kd']==a for x in I.values()) for a in '議諮発請'},'賛否なし',[k for k,x in I.items() if 'v' not in x and x['kd']!='諮'][:12],'不一致',miss[:6],flush=True)
    return dict(id=f"{s['y']}-{s['m']}",y=s['y'],m=s['m'],kind=s['k'],start=op,end=end,url=B+s['u'],parties=parties,names=names,com=C,items=list(I.values()))
if __name__=='__main__':
    S=sessions(); n=int(sys.argv[1]) if len(sys.argv)>1 else 0
    (ROOT/'data/sessions').mkdir(parents=True,exist_ok=True)
    done=[]
    for s in S:
        if not any(re.match('議案',t) and '/gaiyou/' in a for t,a in links(main_html(get(s['u'],fresh=bool(n))))) : continue  # まだ議案が出ていない会期
        done.append(s)
    for s in done[-n:] if n else done:
        s['fresh']=bool(n); d=one(s); (ROOT/f"data/sessions/{d['id']}.json").write_text(json.dumps(d,ensure_ascii=False,indent=0))
    print('印の種類',MARK)
