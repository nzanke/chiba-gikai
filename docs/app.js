'use strict';
// ページ本体（index.html）は最大10分ブラウザに残るので、開くたびに最新の版と照らし、古ければ1度だけ読み直す
const fresh=()=>fetch('version.txt?'+Date.now(),{cache:'no-store'}).then(r=>r.ok?r.text():'').then(v=>{v=v.trim();
 if(/^\d{14}$/.test(v)&&v>document.documentElement.dataset.v&&!location.search.includes(v))location.replace(location.pathname+'?v='+v+location.hash)}).catch(()=>{});
fresh();addEventListener('pageshow',e=>{if(e.persisted)fresh()});
const V=document.documentElement.dataset.v,$=i=>document.getElementById(i);
const E=s=>String(s??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const P={filt:'<path d="M4 5h16l-6 8v6l-4-2v-4z"/>', // 線だけの小さなアイコン
gov:'<path d="M3 10 12 4l9 6M5 10v8M10 10v8M14 10v8M19 10v8M3 20h18"/>',
mem:'<circle cx="12" cy="8" r="4"/><path d="M4 20c1-4 4-6 8-6s7 2 8 6"/>',
star:'<path d="m12 3 2.7 5.8 6.3.8-4.6 4.3 1.2 6.3L12 17.100l-5.600 3.100 1.200-6.300L3 9.600l6.300-.8z"/>',
loop:'<path d="M4 12a8 8 0 0 1 14-5l2 2M20 4v5h-5M20 12a8 8 0 0 1-14 5l-2-2M4 20v-5h5"/>',
ok:'<circle cx="12" cy="12" r="9"/><path d="m8 12 3 3 5-6"/>',
ng:'<circle cx="12" cy="12" r="9"/><path d="m9 9 6 6M15 9l-6 6"/>',
wait:'<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
talk:'<path d="M4 5h16v11H10l-5 4v-4H4z"/>',
off:'<path d="M5 21V4h9v17M14 9h5v12M3 21h18M8 8h3M8 12h3M8 16h3"/>',
vote:'<path d="M4 12h16v8H4zM8 12V4h8v8M10 8l1.500 1.500L14 6.500"/>',
news:'<path d="M4 5h13v14H6a2 2 0 0 1-2-2zM17 9h3v8a2 2 0 0 1-2 2M7 9h7M7 12h7M7 15h4"/>',
doc:'<path d="M6 3h9l4 4v14H6zM15 3v4h4M9 12h7M9 16h7"/>'};
const I=n=>`<svg class="i" viewBox="0 0 24 24" aria-hidden="true">${P[n]}</svg>`;
const CA={条:['条例','doc'],予:['予算','off'],意:['意見書・決議','talk'],請:['請願','mem'],契:['契約','vote'],他:['その他','vote'],人:['人事','mem']};
const KD={議:'議案',諮:'諮問',発:'発議案',請:'請願'};
const PN={自民党:'自民',立憲民:'立憲',公明党:'公明',千政団:'千葉新政策',共産党:'共産',平和党:'平和',国民:'国民',県民声:'県民の声',新政会:'新政会',北総ダ:'北総ダ',リベ民:'リベ民主',市民ネ:'市民ネット',市民力:'市民力',有志:'有志',野田民:'野田民主',未来ち:'未来ちば',自立来:'自立未来',未来ク:'未来クラブ'};
const sd=d=>{const a=d.split('-');return +a[1]+'/'+ +a[2]},NO='<span class="none">なし</span>';
let X,S,L=[],ALL=null,F={},so={k:'',r:0},cur=[];
const load=u=>fetch(`data/${u}.json?v=${V}`).then(r=>{if(!r.ok)throw 0;return r.json()});
const c1=p=>S.p.find(x=>x[0]===p)?.[1]||'無',pn=p=>PN[p]||p;
const GOOD=/^(可決|同意|承認|採択|認定)$/,sc=s=>GOOD.test(s)?'ok':/^(否決|不採択)$/.test(s)?'rj':'lo';
const res=s=>`<span class="s ${sc(s)}">${s}</span>`,knd=c=>`<span class="k" title="${CA[c][0]}">${c}</span>`;
// 可決なら反対した会派、否決・不採択なら賛成した会派。請願の項ごとの賛否は合わせて出す
function brief(b){if(!b.v)return['',b.st==='審議中'?'採決前':'記録なし',[]];const good=GOOD.test(b.st)||b.st==='答申',i=good?2:1,a=S.p.map(x=>x[0]).filter(p=>b.v.some(v=>v[i].includes(p)));
 return good?(a.length?['n','反対',a]:['u','全会一致',[]]):a.length?['y','賛成',a]:['','賛成なし',[]]}
function vcell(b){const[c,l,a]=brief(b),m=[...new Set(a.map(c1))];if(c==='y'&&m.length>9){const o=[...new Set(S.p.map(x=>x[0]).filter(p=>!a.includes(p)).map(c1))];return`<span class="v y ex" title="${E('賛成：'+a.map(pn).join('、'))}">${o.map(x=>`<b class="xo">${E(x)}</b>`).join('')}以外賛成</span>`}return`<span class="v ${c||'z'}" title="${E(l+(a.length?'：'+a.map(pn).join('、'):''))}">${a.length?'':l}${m.map((x,n)=>`<b style="--n:${n}"${n>4?' class="over"':''}>${E(x)}</b>`).join('')}</span>`}
const cmc=b=>{const a=b.cm||[];return a.length?a.length>2?a.length+'委員会':a.map(x=>x[0]).join('・'):'–'};
const by=b=>b.kd==='発'?(b.by?b.by.length>6?b.by.length+'会派':[...new Set(b.by)].join(''):'議員'):b.kd==='請'?'請願':'知事';
const RK=['可決','承認','同意','認定','採択','答申','継続','否決','不採択','審議中'];
const SO={st:['結果',['可決が先','否決が先'],b=>RK.indexOf(b.st)],kd:['種',['種類ごと','種類ごと（逆順）'],b=>Object.keys(CA).indexOf(b.ca)],nm:['件名',['番号順','番号の逆順'],b=>'議諮発請'.indexOf(b.kd)*1e4+b.no],
by:['提出',['知事が先','議員が先'],b=>'議諮発請'.indexOf(b.kd)*100+(b.by||'').length],cm:['委員会',['委員会ごと','委員会ごと（逆順）'],b=>b.cm?b.cm.length>2?99:['総務','企画','健福','環警','商工','農水','県土','文教','議運'].indexOf(b.cm[0][0]):null],
v:['賛否',['割れた順','全会一致が先'],b=>{const[c,,a]=brief(b);return c==='n'?-a.length:c==='y'?-Math.min(a.length,S.p.length-a.length):c==='u'?0:null}]};
function heads(){$('head').innerHTML=Object.entries(SO).map(([k,[n,t]])=>{const on=so.k===k;return`<button type="button" class="h-${k}" data-s="${k}" aria-pressed="${on}" title="${on?`今は${t[so.r]}`:`押すと${t[0]}`}">${n}<svg viewBox="0 0 8 12" aria-hidden="true"><path class="${on&&so.r?'on':''}" d="M4 0 8 5H0z"/><path class="${on&&!so.r?'on':''}" d="M4 12 0 7h8z"/></svg></button>`}).join('')+'<span></span>';
 $('sinfo').innerHTML=so.k?`<b>${SO[so.k][1][so.r]}</b><button type="button" id="undo">元の並びに戻す</button>`:'見出しを押すと並べ替え'}
function sortBy(k){so=k!==so.k?{k,r:0}:so.r||!k?{k:'',r:0}:{k,r:1};heads();draw();const y=$('line').offsetTop;if(scrollY>y)scrollTo(0,y)}
$('head').onclick=e=>{const b=e.target.closest('button');if(b)sortBy(b.dataset.s)};
$('sinfo').onclick=e=>{if(e.target.id==='undo')sortBy('')};
const num=b=>`${KD[b.kd]}第${b.no}号`,dup=b=>/^(契|他|人)$/.test(b.ca);
function row(b){const am=b.am?`<small>${b.am.length>1?(b.am[0][0]==='▲'?'':'＋'):''}${b.am[0]}</small>`:dup(b)?`<small>${b.sm&&b.nm!=='指定管理者の指定'&&b.nm!=='宝くじの発売'?E(b.sm):(b.kd==='議'?'議案':'諮問')+b.no}</small>`:'';
 return `<details class="b" data-k="${b.k}"><summary class="r">${res(b.st)}${knd(b.ca)}<span class="t" title="${E(b.t)}">${E(b.nm)}${am}</span><span class="pb">${E(by(b))}</span><span class="cm" title="${E((b.cm||[]).map(x=>x[1]).join('、'))}">${cmc(b)}</span>${vcell(b)}<span class="o" aria-hidden="true"></span></summary><div class="d"></div></details>`}
const row1=(a,c)=>`<tr${c?` class="${c}"`:''}>${a}</tr>`,sec=(l,n)=>`<tr class="h"><th colspan="${n}">${l}</th></tr>`;
function body(b){const bl=b.bn&&b.bn.map(x=>{const p=S.p.find(p=>p[1]===x&&x!=='無');return p?pn(p[0]):x==='無'?'無所属':x});
 const f=[['番号',num(b)],['提出',b.kd==='発'?(bl?bl.join('、'):'議員'):b.kd==='請'?'県民などからの請願':'知事']];
 if(b.am)f.push(b.am.length>1?['補正額',`${b.am[0]}（補正後 ${b.am[1]}）`]:['予算額',b.am[0]]);if(b.rs)f.push(['結果',b.rs]);if(b.to)f.push(['あて先',b.to]);
 let h=`<p class="full">正式名称：${E(b.t)}</p>`;
 if(b.sm)h+=`<table class="tb sm">${sec('内容',1)}<tr><td><p>${E(b.sm)}</p></td></tr><tr><td><p class="by">AIが${b.g?`<a href="${E(b.g)}">県の「議案の概要」</a>`:b.sp?`<a href="${E(b.sp)}">知事の提案理由説明</a>`:'件名'}などをもとに作成。${b.ca==='契'?'個々の契約の相手や金額は、県議会のサイトの議案一覧には載っていません。':'正確な内容は公式の文書で確認を'}</p></td></tr></table>`;
 h+=`<table class="tb f2">${f.map(([l,x])=>row1(`<th>${l}</th><td>${E(x)}</td>`)).join('')}</table>`;
 h+=votes(b);
 const cs=(b.c||[]).map(([n,r,d,u])=>b.kd==='請'&&/可決/.test(r)?row1(`<td><a href="${E(u)}">${E(n)}常任委員会</a></td><td class="da">${d.map(sd).join('・')}</td><td class="rs">不明<small>公式の表記は「${E(r)}」</small></td>`):row1(`<td><a href="${E(u)}">${E(n)}常任委員会</a></td><td class="da">${d.map(sd).join('・')||'–'}</td><td class="rs ${/不採択|否決/.test(r)?'bad':/可決|採択|承認|同意/.test(r)?'ok1':''}">${E(r.replace('原案','').replace(/[\d０-９].*$/,''))}${/\d.*項/.test(r)?`<small>${E(r.replace(/^\D+/,'').replace(/から|~|～/g,'〜').replace(/項(?=.)/g,''))}</small>`:''}</td>`)).join('');
 h+=`<table class="tb tl"><colgroup><col class="t2"><col class="t3"><col class="t4"></colgroup>${sec('審議の流れ',3)}${row1('<th>会議</th><th>日付</th><th>結果</th>','ph')}${cs||(b.cm?row1(`<td>${E(b.cm.map(x=>x[1]).join('・'))}（${b.kd==='発'?'送付先':'付託先'}）</td><td class="da">–</td><td></td>`):'')}${row1(`<td>本会議の採決</td><td class="da">${b.d?sd(b.d):'–'}</td><td class="rs ${sc(b.st)==='ok'?'ok1':sc(b.st)==='rj'?'bad':''}">${b.st}</td>`)}</table>`;
 const k=[b.pdf&&['請願の本文（PDF）',b.pdf],b.g&&['議案の概要（PDF）',b.g],b.sp&&['知事の提案理由',b.sp],b.v&&['賛否一覧表（PDF）',b.v[0][3]],['会期のページ',S.url]].filter(Boolean);
 return h+`<table class="tb lk"><tr><th>公式</th><td class="off">${k.map(l=>`<a href="${E(l[1])}">${l[0]}</a>`).join('　')}</td></tr></table>`}
function votes(b){if(!b.v)return`<table class="tb">${sec('会派別の賛否',1)}<tr><td>${NO}（賛否の公表なし）</td></tr></table>`;
 const A=S.p.map(p=>p[0]),n=A.length,w=b.v[0][4],bad=sc(b.st)==='rj';
 return`<table class="tb vt"><colgroup><col class="v2"><col span="${n}"></colgroup>${sec('会派別の賛否',n+1)}${row1(`<th>結果</th>${A.map(p=>`<th title="${E(S.p.find(x=>x[0]===p)[2])}"><span class="pw">${E(pn(p).replace('議員',''))}</span><span class="n1">${E(c1(p))}</span></th>`).join('')}`,'ph')}${b.v.map(v=>(v[0]?row1(`<td colspan="${n+1}">第${E(v[0])}項</td>`,'sub'):'')+row1(`<td class="rs ${bad?'bad':sc(b.st)==='ok'?'ok1':''}">${b.st}</td>${A.map(p=>v[1].includes(p)?`<td class="y" title="${E(pn(p))} 賛成">○</td>`:`<td class="n" title="${E(pn(p))} ${w==='y'?'賛成していない':'反対'}">×</td>`).join('')}`)).join('')}</table>`}
const G=[['条例','条'],['予算','予'],['意見書・決議','意'],['請願','請'],['契約・その他の議案','契他',1],['人事の同意','人',1]];
function draw(){cur=L.filter(b=>(!F.ca||F.ca.includes(b.ca))&&(!F.st||b.st===F.st)&&(!F.w||brief(b)[0]!=='u')&&(!F.by||(F.by==='議'?b.kd==='発':/[議諮]/.test(b.kd)))&&(!F.cm||(b.cm||[]).some(x=>x[1]===F.cm))&&(!F.pa||(b.v||[]).some(v=>v[F.pv==='y'?1:2].includes(F.pa))));
 if(so.k){const f=SO[so.k][2],d=so.r?-1:1,m=new Map(cur.map(b=>[b,f(b)]));cur.sort((a,b)=>{const x=m.get(a),y=m.get(b);return x===y?0:x===null?1:y===null?-1:(x-y)*d})}
 const c=k=>L.filter(b=>k.includes(b.kd));
 $('sum').innerHTML=`${S.start?S.start.replace(/-/g,'/')+'〜'+sd(S.end):S.end.replace(/-/g,'/')}　<span class="ib">${cur.length===L.length?`議案 ${c('議諮').length}　発議案 ${c('発').length}　請願 ${c('請').length}`:`${cur.length}件（全${L.length}件中）`}</span>`;
 const narrow=cur.length<L.length;let h='';
 if(so.k)h=cur.map(row).join('');else for(const[n,k,shut]of G){const a=cur.filter(b=>k.includes(b.ca));if(!a.length)continue;const e=a.filter(b=>sc(b.st)==='ok').length,z=a.filter(b=>brief(b)[0]==='u').length;
  h+=`<details class="g" ${shut&&!narrow?'':'open'}><summary>${I(CA[k[0]][1])}${n}<small>${a.length}件、${k==='請'?'採択':k==='人'?'同意':'可決'}${e}${k==='意'||k==='請'?'':`、全会一致${z}`}</small></summary>${a.map(row).join('')}</details>`}
 $('head').hidden=!cur.length;$('list').innerHTML=h||'<p>条件に合うものはありません。</p>'}
async function open(s,k){S=X.sessions.find(x=>x.s===s)||X.sessions[0];$('ses').value=S.s;L=await load(S.s);
 LS={st:RK.filter(x=>L.some(b=>b.st===x)),cm:[...new Set(L.flatMap(b=>(b.cm||[]).map(x=>x[1])))],pa:S.p.map(x=>x[0])};
 for(const i of['st','cm','pa'])if(!LS[i].includes(F[i]))delete F[i];if(!F.pa)delete F.pv;
 if(k){F={};so={k:'',r:0}}heads();filt();draw();if(k){const e=document.querySelector(`[data-k="${k}"]`);if(e){e.closest('.g').open=true;e.open=true;e.scrollIntoView()}}}
let LS={st:[],cm:[],pa:[]};
const FN={ca:v=>v==='契他'?'契約・その他':CA[v][0],by:v=>v==='議'?'議員提出':'知事提出',st:v=>v,w:()=>'賛否が割れた',cm:v=>v,pa:v=>`${pn(v)}が${F.pv==='y'?'賛成':'反対'}`};
function filt(){const on=Object.keys(FN).filter(k=>F[k]),B=(k,v,l)=>`<button type="button" data-f="${k}" data-v="${v}" aria-pressed="${F[k]===v}">${l}</button>`;
 $('fb').innerHTML=I('filt')+'絞り込み'+(on.length?`<b>${on.length}</b>`:'');
 $('chips').innerHTML=on.map(k=>`<button type="button" data-x="${k}" aria-label="${E(FN[k](F[k]))}を外す">${E(FN[k](F[k]))}<span aria-hidden="true">×</span></button>`).join('')+(on.length>1?'<button type="button" class="all" data-x="">すべて外す</button>':'');
 const R=(l,x)=>`<div class="fr"><span>${l}</span><div>${x}</div></div>`,O=(k,l,f)=>`<select data-f="${k}" aria-label="${l}"><option value="">指定なし</option>${LS[k].map(x=>`<option value="${E(x)}"${F[k]===x?' selected':''}>${E(f(x))}</option>`).join('')}</select>`;
 $('panel').innerHTML=R('種類',G.map(g=>B('ca',g[1],FN.ca(g[1]))).join(''))+R('提出',B('by','知','知事提出')+B('by','議','議員提出'))+R('結果',LS.st.map(x=>B('st',x,x)).join('')+B('w','1','賛否が割れた'))+R('会派',O('pa','会派',pn)+(F.pa?B('pv','n','反対した')+B('pv','y','賛成した'):''))+R('委員会',O('cm','委員会',x=>x))}
const setF=(k,v)=>{if(k==='pv')F.pv=v;else if(!v||F[k]===v)delete F[k];else F[k]=v;if(F.pa)F.pv||='n';else delete F.pv;filt();draw()};
$('fb').onclick=()=>{const h=$('panel').hidden;$('panel').hidden=!h;$('fb').setAttribute('aria-expanded',h)};
$('chips').onclick=e=>{const b=e.target.closest('button');if(!b)return;if(b.dataset.x)setF(b.dataset.x,'');else{F={};filt();draw()}};
$('panel').onclick=e=>{const b=e.target.closest('button');if(!b)return;const{f,v}=b.dataset;setF(f,v);$('panel').querySelector(`button[data-f="${f}"][data-v="${v}"]`)?.focus()};
$('panel').onchange=e=>{const k=e.target.dataset.f;setF(k,e.target.value);$('panel').querySelector(`select[data-f="${k}"]`).focus()};
$('list').addEventListener('toggle',e=>{const d=e.target;if(!d.matches?.('.b')||!d.open)return;const c=d.querySelector('.d');if(!c.innerHTML)c.innerHTML=body(L.find(b=>b.k===d.dataset.k))},true);
$('ses').onchange=()=>{location.hash=$('ses').value};
let tm;$('q').oninput=()=>{clearTimeout(tm);tm=setTimeout(find,180)};
async function find(){const q=$('q').value.normalize('NFKC').trim(),s=!!q;$('bar').hidden=$('sinfo').hidden=s;if(s)$('panel').hidden=true,$('fb').setAttribute('aria-expanded',false);if(!q)return draw();ALL||=await load('all');const w=q.split(/\s+/),r=ALL.filter(a=>w.every(x=>(a[1]+' '+a[5]+' '+a[6]).normalize('NFKC').includes(x)));
 $('sum').textContent=`「${q}」 全会期で${r.length}件${r.length>200?'（新しい順に200件を表示）':''}`;$('head').hidden=true;
 $('list').innerHTML=r.slice(0,200).map(a=>`<div class="hit"><a href="#${a[2]}/${a[0]}"><div class="t">${E(a[5])}</div><div class="x">${res(a[3])}<span>${CA[a[4]][0]}</span><span>${X.sessions.find(x=>x.s===a[2]).l}</span></div></a></div>`).join('')}
$('help').onclick=()=>{const h=$('about').hidden;$('about').hidden=!h;$('help').setAttribute('aria-expanded',h)};
const go=()=>{const[s,k]=decodeURIComponent(location.hash.slice(1)).split('/');$('q').value='';$('bar').hidden=$('sinfo').hidden=false;open(s,k).then(()=>{about()}).catch(()=>{$('sum').textContent='データを読み込めませんでした。時間をおいて開き直してください。'})};
function about(){$('about').innerHTML=`<ul><li><span class="s ok lg">可決</span> <span class="s rj lg">否決</span> 結果（同意・承認・採択も緑、不採択も赤）</li><li><span class="v u">全会一致</span></li><li><span class="v n"><b>共</b><b>リ</b></span> 可決した議案に反対した会派</li><li><span class="v y"><b>立</b><b>共</b></span> 否決・不採択になった案に賛成した会派</li></ul>
<p><b>種</b>：条＝条例、予＝予算、意＝意見書・決議、請＝請願、契＝契約、他＝その他、人＝人事の同意。<b>提出</b>は知事か、発議案を出した会派の略字です。</p>
<p><b>この会期の会派の略字</b></p><ul class="pl">${S.p.filter(p=>p[1]!=='無').map(p=>`<li><b>${E(p[1])}</b>　${E(p[2])}</li>`).join('')}<li><b>無</b>　無所属（${S.p.filter(p=>p[1]==='無').map(p=>E(p[0].replace('議員',''))).join('、')||'なし'}）</li></ul>
<p><b>賛否</b>は、県議会が公表している賛否一覧表のままです。知事提出の議案は「反対した会派」、発議案と請願は「賛成した会派」だけが表に載るため、発議案と請願の×は「賛成していない」という意味で、退席や欠席も含まれることがあります。同じ会派の中で割れたかどうかは、表からはわかりません。</p>
<p><b>委員会</b>は2文字に略しています（総務＝総務防災、企画＝総合企画企業、健福＝健康福祉、環警＝環境生活警察、商工＝商工労働、県土＝県土整備、議運＝議会運営）。行を開いて委員会名を押すと、審査結果と主な質疑の概要を読めます。</p>
<p><b>内容の説明</b>は、県の「議案の概要」や知事の提案理由説明をもとにAI（Claude）が短く書いたものです。契約など、知事がまとめて説明した議案には同じ説明が付きます。</p>`}
load('index').then(d=>{X=d;$('ses').innerHTML=d.sessions.map(s=>`<option value="${s.s}">${s.l}</option>`).join('');
 $('foot').innerHTML=`<p>${d.updated.replace(/-/g,'/')}更新。出典：千葉県議会「定例会の概要」「常任委員会審査結果」、千葉県「県議会議案」「県議会での知事のあいさつ」。各ページの情報を加工して作成。</p>`;go()}).catch(()=>{$('sum').textContent='データを読み込めませんでした。'});
addEventListener('hashchange',go);
