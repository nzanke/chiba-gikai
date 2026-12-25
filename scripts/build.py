"""data/ から画面用の docs/data/ を作る"""
import re,json,time
from pathlib import Path
R=Path(__file__).resolve().parent.parent; J=lambda p,d=None:json.loads((R/p).read_text()) if (R/p).exists() else d
SM=J('data/summary.json',{})
P1={'自民党':'自','立憲民':'立','公明党':'公','千政団':'千','共産党':'共','平和党':'平','国民':'国','県民声':'声','新政会':'新','北総ダ':'北','リベ民':'リ','市民ネ':'ネ','市民力':'市','有志':'有','野田民':'野','未来ち':'ち','自立来':'来','未来ク':'未'}
CS={'総務防災':'総務','総合企画企業':'企画','健康福祉':'健福','環境生活警察':'環警','商工労働':'商工','農林水産':'農水','県土整備':'県土','文教':'文教','議会運営':'議運','決算審査':'決算','予算':'予算'}
def cat(x):
    t=x['t']
    if x['kd']=='請': return '請'
    if re.search('意見書|決議',t): return '意'
    if re.search('につき同意|の選任|の任命',t): return '人'
    if re.search(r'予算(（.*）)?$|決算',t): return '予'
    if re.search('(条例|規則).{0,12}の(制定|廃止)',t) and '規約' not in t: return '条'
    return '契' if re.search('契約',t) else '他'
AL=[('行政手続における特定の個人を識別するための番号','改正マイナンバー利用条例'),('公衆に著しく迷惑をかける暴力的不良行為','改正迷惑防止条例'),('^住民基本台帳法に基づく本人確認','改正住基ネット利用条例'),('電磁的記録式投票機','県議選電子投票条例'),('太陽光発電施設の規制','太陽光発電施設規制条例'),('^刑法等の一部を改正する法律の施行','拘禁刑創設に伴う関係条例整理条例'),('千葉県知事の権限に属する事務の処理の特例','改正事務処理特例条例（市町村への権限移譲）'),('^千葉県議会議員及び千葉県知事の選挙における選挙運動用自動車','改正選挙公費負担条例'),('義務教育諸学校等の教育職員の給与','改正教職員給与特別措置条例'),('合衆国軍隊の構成員','改正県税条例など'),('^障害者の日常生活及び社会生活','改正障害福祉サービス事業基準条例など'),('^指定居宅サービス等の事業','改正介護サービス事業基準条例など'),('^県が設置する専用水道','改正水道技術管理者資格条例など'),('^千葉県立都市公園に係る移動等円滑化','改正都市公園バリアフリー基準条例'),('^流域下水道の構造の技術上','改正流域下水道構造基準条例など'),('特定金属類取扱業','特定金属類取扱業規制条例')]
def name(x,y):
    t=x['t'].replace('(','（').replace(')','）')
    if x['c_']=='条':
        for k,v in AL:
            if re.search(k,t): return v
    if x['c_']=='予':
        m=re.match(r'令和(\d+)年度(?:千葉県)?(特別会計)?(.*)$',t)
        return (f'{m[1]}年度 ' if '補正' not in m[3] or int(m[1])!=y else '')+m[3] if m else t
    t=re.sub('^千葉県(?=.{4})(?!知事|議会|民|立|と|内)','',t) if x['c_']=='条' else t
    t=re.sub('につき同意を求めることについて$|につき同意を求めること$','',t)
    if x['c_']=='条':
        t=re.sub('の制定について$|について$','',t)
        m=re.match(r'(.*?(?:条例|規則))(等)?の一部を改正する(?:等の)?(?:条例|規則)(?:等)?$',t)
        if m: return '改正'+m[1]+('など' if m[2] else '')
        return re.sub(r'を廃止する条例$','の廃止',t)
    t=re.sub('について$','',t)
    return {'当せん金付証票の発売':'宝くじの発売'}.get(t,t)
def st(s):
    s=s.replace('原案','')
    if '答申' in s: return '答申'
    return next((k for k in ('不採択','採択','継続','否決','可決','同意','承認','認定') if k in s),s or '審議中')
def yen(n):
    n=int(n.replace('▲','-').replace(',','')); a=abs(n)
    s=f'{a//1000000}兆{a%1000000//100:,}億' if a>=1000000 else f'{a//100:,}億' if a>=10000 else f'{a/100:g}億' if a>=100 else f'{a*100:,}万'
    return ('▲' if n<0 else '')+s+'円'
def amount(x,g):
    n=g and g.get('n') or []; v=[int(i.replace('▲','-').replace(',','')) for i in n]
    if x['c_']!='予': return
    if len(v)==3 and '補正' in x['t'] and abs(v[0]+v[1]-v[2])<=1: return [yen(n[1]),yen(n[2])]
    if len(v)==1 and '補正' not in x['t'] and v[0]>0: return [yen(n[0])]
GEN=[('^指定管理者の指定','公の施設の指定管理者を決める'),('^当せん金付証票','宝くじの発売'),('^包括外部監査契約','外部の専門家に県の監査を頼む契約'),('^市町村が負担すべき金額','県が行う事業の費用のうち、市町村が負担する額を決める')]
out=[];al=[]
F=sorted((R/'data/sessions').glob('*.json'),key=lambda f:[int(i) for i in f.stem.split('-')],reverse=True)
for i_,f in enumerate(F):
    d=json.loads(f.read_text())
    for h in F[i_+1:]:  # 採決前の会期は、前の会期の会派の並びを使う
        if d['parties']: break
        e=json.loads(h.read_text()); d['parties'],d['names']=e['parties'],d['names'] or e['names']
    g=J(f'data/gaiyou/{f.stem}.json',{'g':{},'sp':{}}); L=[]; sm=SM.get(f.stem,{})
    nm=d['names']; full={}
    for i,l in enumerate(nm):
        k=l.replace(' ','')
        if k in P1 and i>=2: full[k]=nm[i-2]
    C={c['n']:c for c in d['com']}; last=max((max(c['d']) for c in d['com'] if c['d']),default='')
    for x in d['items']:
        x['c_']=cat(x); s=st(x['st']); n=str(x['no']); gg=g['g'].get(n) if x['kd']=='議' else None
        V=[]
        for v in x.get('v',[]):
            y=[p for p in d['parties'] if (p in v['p'])==(v['w']=='y')]
            V.append([re.sub('第|項','',v.get('s','')).replace('ないし','〜').replace('から','〜').replace('、','・'),y,[p for p in d['parties'] if p not in y],v['u'],v['w']])
        cm=list(dict.fromkeys([c[0] for c in x.get('c',[])]+x.get('cm',[])))
        r=dict(k=x['k'],kd=x['kd'],no=x['no'],ca=x['c_'],t=x['t'],nm=name(x,d['y']),st=s,rs=x['st'] if s not in x['st'] or len(x['st'])>len(s)+2 else '',d=x['d'],by=[re.sub('.*議員$','無',i) for i in x.get('by','').split('、') if i],bn=[i for i in x.get('by','').split('、') if i],
            cm=[[CS.get(c,c[:2]),c] for c in cm],c=[[c,r_,C[c]['d'],C[c]['u']] for c,r_ in x.get('c',[]) if c in C],v=V,to=x.get('to',''),pdf=x.get('pdf',''),
            sm=sm.get(x['k']) or (next((b for a,b in GEN if re.search(a,x['t'])),'') if x['kd']=='議' else ''),am=amount(x,gg),g=gg['u'] if gg else '',sp=g['sp'].get('u','') if x['kd']=='議' else '')
        L.append({a:b for a,b in r.items() if b not in ('',None,[])})
        al.append([x['k'],x['t'],f.stem,s,x['c_'],r['nm'],r.get('sm','')])
    lab=f"令和{d['y']}年{d['m']}月{d['kind']}会"
    meta=dict(s=f.stem,l=lab,start=d['start'],end=d['end'],url=d['url'],p=[[p,P1.get(p,'無'),full.get(p,'無所属' if p.endswith('議員') else p)] for p in d['parties']],n=len(L))
    (R/f'docs/data/{f.stem}.json').write_text(json.dumps(L,ensure_ascii=False,separators=(',',':'))); out.append(meta)
W=lambda p,o:(R/p).write_text(json.dumps(o,ensure_ascii=False,separators=(',',':')))
W('docs/data/index.json',dict(updated=time.strftime('%Y-%m-%d',time.gmtime(time.time()+32400)),sessions=out)); W('docs/data/all.json',al)
v=time.strftime('%Y%m%d%H%M%S'); p=R/'docs/index.html'
if p.exists(): t=p.read_text(); t=re.sub(r'\?v=\w*','?v='+v,t); p.write_text(re.sub(r'data-v="\w*"',f'data-v="{v}"',t))
(R/'docs/version.txt').write_text(v)
print(len(out),'会期',len(al),'件')
