"""公式の「議案の概要」と知事の提案理由説明を議案番号に結びつけ、data/gaiyou/ に置く"""
import sys,io,json,subprocess
from fetch import *
from collect import ROOT,Z,nums
W=re.compile(r'^\s*議案第\s*([0-9０-９ ]+)\s*号\s*(.*)$')
def pdf(b):
    t=subprocess.run(['pdftotext','-layout','-','-'],input=b,capture_output=True).stdout.decode()
    out={};k=None
    for l in t.translate(Z).split('\n'):
        m=W.match(l)
        if m: k=int(m[1].replace(' ',''));out.setdefault(k,[]).append(m[2])
        elif k and not re.search(r'提出予定案件表|議案番号|^\s*\d+\s*$|^\s*$',l): out[k].append(l)
    r={}
    for k,ls in out.items():
        s='\n'.join(re.sub(r'(?<=[^\x00-\x7f]) +(?=[^\x00-\x7f])','',re.sub(r'  +',' ',l)).strip() for l in ls)
        m=re.search(r'【担当課】\s*(\S+)',s); y=re.search(r'補\s*正\s*額|予算額',s)
        r[k]=dict(x=re.sub(r'【担当課】.*','',s,flags=re.S).strip(),dep=m[1] if m else '')
        if y:
            n=re.findall(r'▲?[\d,]{3,}',s.split('内容')[0]); r[k]['n']=n[:3]
    # 担当課は、まとめて最後に書かれることがある（予算）
    return r
def speech(h):
    out={}
    for p in re.split(r'</p>|<br ?/?>|\n',h):
        p=re.sub(r'\s','',text(p)).translate(Z)
        for se in p.split('。'):
            if '議案第' not in se: continue
            A=list(re.finditer(r'(?:また、|次に、|続いて、)?((?:議案)?第\d+号(?:(?:から|ないし|、|及び|並びに|と|まで)*(?:議案)?第?\d+号(?:まで)?)*)[^、。]{0,14}?は、?',se))
            for i,m in enumerate(A):
                body=se[m.end():A[i+1].start() if i+1<len(A) else None].strip('、')
                for n in nums(m[1]): out.setdefault(n,body)
    return out
def run(d,fresh=False):
    r=json.loads(p.read_text()) if (p:=ROOT/f"data/gaiyou/{d['id']}.json").exists() else {}
    ix=[(re.sub('千葉','',t),a) for t,a in links(main_html(get('/zaisei/gian.html',fresh)))]
    nm=f"令和{d['y']}年{d['m']}月{d['kind']}"
    pg=next((a for t,a in ix if t.startswith(nm)),None); g={}
    if pg and get(pg,fresh):
        h=main_html(get(pg)); r['page']=B+pg; i=h.find('議案書</h'); 
        for t,a in links(h):
            if a.endswith('.pdf') and re.search('gaiyou|annk',a):
                for k,v in pdf(get(a)).items(): g[k]=dict(v,u=B+a)
    ks=[(t.replace('千葉',''),a) for t,a in links(main_html(get('/zaisei/chijishitsu/aisatsu/index.html',fresh)))]
    sp={}
    for t,a in ks:
        if t.startswith(nm) and get(a):
            sp.setdefault('u',B+a)
            for k,v in speech(main_html(get(a))).items(): sp[k]=v
    r.update(g=g,sp=sp); p.parent.mkdir(exist_ok=True,parents=True); p.write_text(json.dumps(r,ensure_ascii=False,indent=0)); return r
if __name__=='__main__':
    F=sorted((ROOT/'data/sessions').glob('*.json'),key=lambda f:[int(x) for x in f.stem.split('-')])
    if len(sys.argv)>1: F=F[-int(sys.argv[1]):]
    for f in F:
        d=json.loads(f.read_text()); r=run(d,len(sys.argv)>1); I=[x for x in d['items'] if x['kd']=='議']
        print(d['id'],'議案',len(I),'概要あり',len(r['g']),'知事説明あり',len(r['sp'])-1,'どちらもなし',[x['no'] for x in I if x['no'] not in r['g'] and x['no'] not in r['sp']][:20])
