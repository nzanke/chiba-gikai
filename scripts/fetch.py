"""県議会サイトの取得。一度取ったものは cache/ に置いて使い回す"""
import os,re,hashlib,time,urllib.request,urllib.parse
from html import unescape
from pathlib import Path
B='https://www.pref.chiba.lg.jp'
C=Path(os.environ.get('GIKAI_CACHE') or Path(__file__).resolve().parent.parent/'cache')
def path(u):
    return C/(re.sub(r'[^A-Za-z0-9._-]','_',urllib.parse.urlparse(u).path.strip('/'))[-150:])
def get(u,fresh=False):
    """中身（bytes）を返す。なければ None"""
    u=urllib.parse.urljoin(B,u); p=path(u)
    if p.exists() and not fresh: return p.read_bytes() or None
    C.mkdir(parents=True,exist_ok=True)
    for i in range(3):
        try:
            r=urllib.request.Request(u,headers={'User-Agent':'chiba-gikai (nzanke.github.io)'})
            b=urllib.request.urlopen(r,timeout=30).read(); p.write_bytes(b); time.sleep(.2); return b
        except urllib.error.HTTPError as e:
            if e.code==404: p.write_bytes(b''); return None
        except Exception: pass
        time.sleep(2*(i+1))
    raise SystemExit('取得できません: '+u)
def main_html(b):
    h=b.decode('utf8','replace'); i=h.find('ここから本文'); j=h.find('お問い合わせ',i)
    return h[i:j if j>0 else None]
def text(h):
    return re.sub(r'\s+',' ',unescape(re.sub(r'<[^>]+>','',re.sub(r'<br ?/?>',' ',h)))).strip()
def links(h):
    return [(text(t),a) for a,t in re.findall(r'<a [^>]*href="([^"]+)"[^>]*>(.*?)</a>',h,re.S)]
FIRST=6  # 令和6年から
def sessions():
    out=[]
    y=FIRST
    while True:
        b=get(f'/gikai/giji/gaiyou/r{y}/'+'index.html',fresh=y>=8 and not os.environ.get('GIKAI_CACHE'))
        if not b: break
        for t,a in links(main_html(b)):
            m=re.fullmatch(r'(\d+)月(定例|臨時)県議会',t)
            if m: out.append(dict(y=y,m=int(m[1]),k=m[2],u=a))
        y+=1
    return sorted(out,key=lambda s:(s['y'],s['m']))
