"""The Flight of 52. Pure Python 3.9+ reads the saved counts. No network calls."""
from pathlib import Path
from math import sqrt, sin, cos, pi, tau, tanh, ceil, floor
from cmath import phase, rect
from collections import Counter
from types import SimpleNamespace as S
import io, csv, json, colorsys, html, hashlib, zipfile, re, itertools

SITES=((141,140,142),(3,2,4),(51,50,52),(105,104,106))
def parse(raw):
    counts={}
    for x in csv.DictReader(io.StringIO(raw)):
        key=(int(x['group'][1:])-1,int(x['block']),int(x['prepared'],2),int(x['measured'],2))
        assert key not in counts and int(x['count'])>=0
        counts[key]=int(x['count'])
    assert set(counts)=={(g,h,i,j) for g in range(4) for h in [1,2] for i in range(8) for j in range(8)}
    assert all(sum(counts[g,h,i,j] for j in range(8))==768 for g,h,i,_ in counts)
    return counts

def collect(c,mode):
    # Collapse source blocks only after selecting the requested measurement set.
    blocks=[int(mode)] if mode in ('1','2') else [1,2]
    bins=Counter()
    for (g,h,i,j),n in sorted(c.items()):
        if h in blocks:
            if mode=='ideal': j=i
            bins[g,i,j]+=n
    return bins

def sign(p,b):
    return 1-2*((p>>b)&1)
def rgb(h,s,l):
    return '#%02x%02x%02x'%tuple(round(v*255) for v in colorsys.hls_to_rgb(h%1,l,s))
def xy(z):return f'{z.real:.4f} {z.imag:.4f}'
def vec(z):return [round(z.real,5),round(z.imag,5)]
def unit(a):return rect(1.,a)
def pathD(curve):
    return 'M'+xy(curve[0])+' C'+' '.join(xy(t) for t in curve[1:])
def area(curve):
    # Cubic line integral of (x dy - y dx)/2. Degree five, exactly 3 Gauss points.
    total=0.
    for i in range(0,len(curve)-1,3):
        a,b,c,d=curve[i:i+4]
        for v,w in ((-sqrt(.6),5/9),(0,8/9),(sqrt(.6),5/9)):
            t=(v+1)/2;s=1-t
            p=s**3*a+3*t*s*s*b+3*t*t*s*c+t**3*d
            dp=3*(s*s*(b-a)+2*s*t*(c-b)+t*t*(d-c))
            total+=(p.conjugate()*dp).imag*w/4
    return abs(total)

def statistics(c,mode):
    bins=collect(c,mode)
    total=sum(bins.values())
    sites=[];events=[]; groups=[]
    for g,qubits in enumerate(SITES):
        nodes=[]
        for bit,q in enumerate(qubits):
            w=[bins[g,i,i^(1<<bit)] for i in range(8)]
            n=sum(w)
            if not n: continue
            # Walsh contrasts of the three prepared bits, ordered with the changed bit first.
            def contrast(*bits):
                return sum(val*sign(sum((i>>((bit+b)%3))&1 for b in bits),0) for i,val in enumerate(w))/n
            a,j,k,jk,aj,ak,ajk=[contrast(*bs) for bs in [(0,),(1,),(2,),(1,2),(0,1),(0,2),(0,1,2)]]
            u=sum(w[i] for i in range(8) if sign(i,bit)>0)
            site=S(g=g,b=bit,q=q,w=w,n=n,rate=n/(total/4),a=a,j=j,k=k,jk=jk,aj=aj,ak=ak,ajk=ajk,up=u,down=n-u)
            sites.append(site);nodes.append(site)
        multi=[]
        for i in range(8):
            for j in range(8):
                if (i^j) in (3,5,6,7):
                    for r in range(bins[g,i,j]):
                        e=S(g=g,i=i,j=j,mask=i^j,seq=r,count=bins[g,i,j])
                        multi.append(e);events.append(e)
        groups.append(S(g=g,nodes=nodes,multi=multi,n=sum(v.n for v in nodes)+len(multi)))
    errors=sum(t.n for t in sites)+len(events)
    assert errors==sum(n for (g,i,j),n in bins.items() if i!=j)
    return S(mode=mode,sites=sites,groups=groups,events=events,total=total,errors=errors,f=errors/total)

def place(st):
    # Rank the two spectator imbalances. A tie gets the midrank.
    def score(v,field):
        arr=[getattr(x,field) for x in st.sites]
        val=getattr(v,field)
        rank=(sum(x<val for x in arr)-sum(x>val for x in arr))/len(arr)
        return .8*rank+.2*tanh(6*val)
    for v in st.sites:
        v.z=737*score(v,'j')-500j*score(v,'k')
        m=sqrt(v.n*49152/st.total)
        v.d=complex(v.aj,v.ak)
        v.rot=unit(phase(v.d)+v.a*pi/2)
        v.width=1.8+.18*m
        v.r=m*6.4
        v.color=rgb((1-st.f)/6+v.a/3+v.a**3/5,1-st.f*.93,.50+.063*v.a)

def body(v):
    # Periodic boundary sampled in reflected Gray order. Four adjacent samples meet
    # at a cardinal-spline cubic segment. A stronger imbalance pulls one end to a cusp.
    a=v.a; bias=abs(a); w=v.w
    pts=[]
    for k in range(8):
        j=k^(k>>1)
        t=k*tau/8
        rho=.38+.62*sqrt(8*w[j]/v.n)
        x=rho*cos(t)
        y=rho*sin(t)
        x+=.46*v.jk*y+.34*tanh(v.ajk*7)*y*y
        y=y*(1-.96*bias*cos(t))+.70*tanh(7*v.jk)*x*x
        pts.append(complex(x,y))
    # Tangent magnitude is reduced at the stronger cusp.
    tangent=[(pts[(i+1)%8]-pts[(i-1)%8])*(1-min(.98,bias) if i==0 else 1)/6 for i in range(8)]
    c=[pts[0]]
    for i in range(8):
        k=(i+1)%8
        c+=[pts[i]+tangent[i],pts[k]-tangent[k],pts[k]]
    stretch=1.08+1.70*abs(tanh(7*v.ajk))+.24*bias
    scale=sqrt(pi*v.r**2/area(c))
    return [v.z+v.rot*complex(x.real*stretch,x.imag/stretch)*scale for x in c]

def paint(st):
    place(st)
    ink=rgb(.5+st.f,.3*st.f,st.f*.42)
    paper=rgb(st.f*1.5,.91,1-st.f*.52)
    st.ink=ink; st.paper=paper; st.marks=[]
    def mark(kind,source,fill,stroke,lw,shape,desc,**fields):
        st.marks.append(dict(id=kind+str(len(st.marks)+1),kind=kind,source=source,fill=fill,stroke=stroke,
          width=round(lw,4),shape=shape,desc=desc,**fields))
    def line(kind,source,c,fill,stroke,lw,desc,**fields):
        mark(kind,source,fill,stroke,lw,'<path d="'+pathD(c)+('Z' if c[0]==c[-1] else '')+'"/>',desc,points=[vec(p) for p in c],**fields)
    def dot(kind,source,z,r,fill,stroke,lw,desc,**fields):
        mark(kind,source,fill,stroke,lw,f'<circle cx="{z.real:.4f}" cy="{z.imag:.4f}" r="{r:.4f}"/>',desc,center=vec(z),radius=round(r,4),**fields)
    for v in sorted(st.sites,key=lambda x:-x.n):
        c=body(v)
        assert abs(area(c)-pi*v.r**2)<.001
        v.src=f'Q{v.q}';v.desc=f'Q{v.q} · {v.n:,} single-bit changes · {v.up:,} up / {v.down:,} down'
        v.dark=abs(v.ajk)*sqrt(v.n)>1
        line('field',v.src,c,ink if v.dark else v.color,ink,v.width,v.desc,count=v.n)
    for gg in st.groups:
        vs=gg.nodes
        if len(vs)<2: continue
        seq=sorted(vs,key=lambda v:v.b)
        a,b,c=seq[0],seq[len(seq)//2],seq[-1]
        source=f'G{gg.g+1}';desc=f'{source} · '+', '.join(v.src for v in seq)+f' · {gg.n:,} mismatches'
        width=1.55+sqrt(gg.n/st.total)*10
        curve=[a.z,a.z+(b.z-a.z)/3+a.rot*380,b.z-(c.z-a.z)/5-b.rot*295,b.z,b.z+(c.z-a.z)/5+b.rot*295,c.z+(b.z-c.z)/3+c.rot*380,c.z]
        line('link',source,curve,'none',ink,width,desc)
        # The group's largest and smallest counts open a tapered return stroke.
        pole=max(seq,key=lambda v:v.n)
        low=min(seq,key=lambda v:v.n)
        delta=low.z-pole.z
        weight=abs(pole.a-low.a)
        lever=delta*(.5+1j*tanh(4*(pole.ajk-low.ajk)))
        ctr=pole.z+lever
        tip=low.z+low.rot*abs(delta)*.33
        line('bow',source,[pole.z,ctr,tip,low.z,tip+.03j*delta*weight,ctr-.14j*delta*weight,pole.z],
             ink,ink,width*.48,desc)
    for v in st.sites:
        # A narrow line records the imbalance within a field.
        p=v.z; t=v.rot; q=v.r
        h=2.7*tanh(v.jk*8)
        far=p+t*q*(1.50+.88*abs(v.a)+h*1j)
        inside=p+v.r*v.rot*(.4+v.aj*1j)
        c=[p,inside+1j*t*q*.94,far-1j*t*q*.39,far,far-1j*t*q*.39,inside+1j*t*q*(.94+v.a*.68),p]
        line('accent',v.src,c,ink,ink,v.width*.59,v.desc)
        if abs(v.a)>abs(v.j)+abs(v.k)+abs(v.aj)+abs(v.ak)+abs(v.ajk)+abs(v.jk):
            # Two directional totals set the size and eccentricity of a countermark.
            R=1.34*sqrt(q)*(1+abs(v.a))**1.69
            dot('halo',v.src,p,R,paper,v.color if v.dark else ink,v.width*1.15,v.desc)
            dot('nucleus',v.src,p+t*(.40*v.a*R),R*abs(v.a)*.43,ink,'none',0,v.desc)
        else:
            dot('hub',v.src,p,sqrt(q)*(1+abs(v.a)),paper if v.dark else ink,'none',0,v.desc)
            if v.jk>0:
                dot('terminal',v.src,far,(1+abs(v.j))*sqrt(q),v.color,ink,v.width*.75,v.desc)
    occupied=[(v.z,v.r*.69) for v in st.sites]
    for gg in st.groups:
        for e in gg.multi:
            # The roots of unity describe the prepared word, and the observed word steers the spread.
            participants=[v for v in gg.nodes if (e.mask>>v.b)&1]
            center=sum(v.z for v in participants)/(len(participants) or 1)
            phi=tau*e.i/8+tau*e.j/16+phase(sum(v.rot for v in participants))
            offset=unit(phi)*(.31*abs(center)+320)
            loc=center+offset
            if e.count>1:
                loc+=unit(phi+e.seq*pi*(3-sqrt(5)))*sqrt(e.seq)*38
            rad=(e.mask+2.3)*sqrt(2*24576/st.total)
            extent=rad*(7.2 if e.count==1 else 1)
            # Prefer the first free angular slot for a distinguishable mark.
            for slot in range(64):
                test=center+(loc-center)*unit((1 if slot%2==1 else -1)*((slot+1)//2)*tau/64)
                if abs(test.real)+extent>948 or abs(test.imag)+extent>660: continue
                if all(abs(test-z)>radius+extent+8 for z,radius in occupied):
                    loc=test; break
            occupied.append((loc,extent))
            desc=f'G{gg.g+1} · {e.i:03b} → {e.j:03b} · event {e.seq+1} of {e.count} in this bin'
            fields=dict(prepared=e.i,observed=e.j,ordinal=e.seq+1,count=1)
            if e.count==1:
                rays=[]
                for k in range(e.mask+1):
                    line_direction=unit(phi+k*pi/(e.mask+1))
                    length=rad*(5.0+2.1*sign(e.i,k%3))
                    rays.append((loc-length*line_direction,loc+length*line_direction))
                d=' '.join('M'+xy(a)+'L'+xy(b) for a,b in rays)
                mark('event',f'G{gg.g+1}','none',ink,rad*.42,f'<path d="{d}"/>',desc,center=vec(loc),**fields)
            else:
                dot('event',f'G{gg.g+1}',loc,rad,ink,'none',0,desc,**fields)
    return st

def render(st,box):
    out=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{box}" width="{box.split()[2]}" height="{box.split()[3]}">',
         '<title>The Flight of 52</title>',f'<desc>IBM Kingston, {st.mode}. {st.errors:,} mismatches in {st.total:,} calibration shots.</desc>']
    x,y,w,h=box.split()
    out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{st.paper}"/>')
    for m in st.marks:
        out.append(f'<g id="{m["id"]}" data-source="{m["source"]}" fill="{m["fill"]}" stroke="{m["stroke"]}" stroke-width="{m["width"]}" stroke-linecap="round" stroke-linejoin="round"><title>{html.escape(m["desc"])}</title>{m["shape"]}</g>')
    return '\n'.join(out+['</svg>'])

def cubic_samples(m,n=64):
    pts=[complex(*p) for p in m['points']]
    for i in range(0,len(pts)-1,3):
        a,b,c,d=pts[i:i+4]
        for k in range(n):
            t=k/n; u=1-t
            yield u**3*a+3*u*u*t*b+3*u*t*t*c+t**3*d
    yield pts[-1]

def fit(sheets):
    # Common frame for comparison, based on the envelopes of all three prints.
    a=[];b=[]
    for st in sheets:
        for m in st.marks:
            r=m['width']/2
            if 'points' in m:
                pts=list(cubic_samples(m))
            elif 'radius' in m:
                pts=[complex(*m['center'])];r+=m['radius']
            else:
                vals=list(map(float,re.findall(r'[-.0-9]+',m['shape'])))
                pts=[complex(x,y) for x,y in zip(vals[::2],vals[1::2])]
            for z in pts:
                a.extend([z.real-r,z.real+r]);b.extend([z.imag-r,z.imag+r])
    if not a: return '-1 -1 2 2'
    pad=ceil(sqrt((max(a)-min(a))*(max(b)-min(b)))/12)
    x=floor(min(a))-pad;y=floor(min(b))-pad
    return f'{x} {y} {ceil(max(a))+pad-x} {ceil(max(b))+pad-y}'

def make(c):
    sheets=[paint(statistics(c,mode)) for mode in ('pooled','1','2','ideal')]
    return sheets,fit(sheets)

def records(st):
    # Each field accounts for its eight input counts. Each multibit mark accounts for one.
    # All other elements are encodings of these same counts and add zero to the tally.
    rows=[]
    for v in st.sites:
        rows.append(dict(group=v.g+1,bit=v.b,site=v.q,up=v.up,down=v.down,total=v.n,
            counts=v.w,A=v.a,J=v.j,K=v.k,JK=v.jk,AJ=v.aj,AK=v.ak,AJK=v.ajk,
            center=vec(v.z),rotation=phase(v.rot),area=pi*v.r**2,
            color=st.ink if v.dark else v.color,width=v.width))
    return dict(mode=st.mode,shots=st.total,errors=st.errors,multi=len(st.events),
        ink=st.ink,paper=st.paper,sites=rows,marks=st.marks)

def check(data,sheets,box):
    shuffled=dict(reversed(list(data.items())))
    again,box2=make(shuffled)
    assert box2==box
    assert all(render(s,box)==render(r,box2) for s,r in zip(sheets,again))
    for s in sheets:
        bins=collect(data,s.mode)
        recovered=Counter()
        assert len(set(m['id'] for m in s.marks))==len(s.marks)
        assert sum(m.get('count',0) for m in s.marks)==s.errors
        for m in s.marks:
            if m['kind']=='field':
                v=next(a for a in s.sites if a.src==m['source'])
                for i,n in enumerate(v.w): recovered[v.g,i,i^(1<<v.b)]+=n
                assert abs(area([complex(*p) for p in m['points']])/(pi*v.r**2)-1)<1e-5
            elif m['kind']=='event':
                recovered[int(m['source'][1:])-1,m['prepared'],m['observed']]+=1
        assert all(recovered[g,i,j]==(n if i!=j else 0) for (g,i,j),n in bins.items())
        assert sum(recovered.values())==s.errors
    assert sheets[0].errors==sheets[1].errors+sheets[2].errors
    assert not sheets[-1].marks and sheets[-1].paper=='#ffffff'
    # Test the main path again with all observations corrected, independently of the gallery switch.
    perfect={key:768*int(key[2]==key[3]) for key in data}
    assert not paint(statistics(perfect,'pooled')).marks

LABELS={'pooled':'The_Flight_of_52','1':'Block_1','2':'Block_2','ideal':'Zero_error_control'}
def gallery(sheets,box,raw):
    entry={}
    for s in sheets:
        item=records(s)
        item.update(svg=render(s,box),filename=LABELS[s.mode]+'.svg')
        entry[s.mode]=item
    return TEMPLATE.replace('@@DATA@@',json.dumps(entry,ensure_ascii=False).replace('</','<\\/')).replace('@@CSV@@',json.dumps(raw))

def build(raw,folder):
    folder=Path(folder)
    folder.mkdir(parents=True,exist_ok=True)
    data=parse(raw)
    sheets,box=make(data)
    check(data,sheets,box)
    ledger=[]
    for s in sheets:
        svg=render(s,box)
        (folder/(LABELS[s.mode]+'.svg')).write_bytes(svg.encode())
        obj=records(s)
        obj['svg_sha256']=hashlib.sha256(svg.encode()).hexdigest()
        ledger.append(obj)
        print(f'{LABELS[s.mode]:20}  {s.total:,} preparations   {s.errors:,} differences   {len(s.marks)} marks')
    (folder/'mark_ledger.json').write_text(json.dumps(ledger,indent=2,ensure_ascii=False),encoding='utf8')
    (folder/'calibration.csv').write_bytes(raw.encode())
    (folder/'The_Flight_of_52.html').write_text(gallery(sheets,box,raw),encoding='utf8')
    return sheets,box

TEMPLATE=r'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>The Flight of 52 · Art from Qubit</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f8f8f5;color:#171715;font:15px/1.5 system-ui,sans-serif}main{max-width:1650px;margin:auto;padding:clamp(16px,3vw,52px)}
h1,h2,p{margin:0}h1,h2,.headline{font-family:Georgia,serif;font-weight:400;letter-spacing:-.045em}h1{font-size:clamp(38px,4.6vw,80px);line-height:1.08}h2{font-size:29px;line-height:1.2}
.top,.bar,.label,.under,.tools{display:flex;align-items:center;gap:12px;flex-wrap:wrap;justify-content:space-between}
.k,.label,.sub{font:12px/1.4 ui-monospace,monospace;text-transform:uppercase;letter-spacing:.08em}.k{color:#1835aa}.sub{color:#606059;letter-spacing:.04em}.top{padding:0 0 12px;border-bottom:1px solid #252525}.bar{margin:22px 0}.tools{gap:5px;justify-content:start}
button{font:inherit;font-size:14px;border:1px solid #cccac2;background:transparent;cursor:pointer;color:inherit;padding:9px 14px;border-radius:22px}
button:hover,button:focus-visible{background:#eceae1}button[aria-pressed=true]{color:white;background:#1b1b19;border-color:#1b1b19}
.grid{display:grid;grid-template-columns:minmax(0,1fr) 302px;gap:clamp(18px,2.4vw,38px)}
#art{display:flex;align-items:center;flex-direction:column;justify-content:center;gap:15px}
.panel{width:100%}.panel svg{width:100%;height:auto;display:block;box-shadow:0 0 0 1px #d8d7d0}svg g{transition:opacity .1s;cursor:crosshair}svg g.dim{opacity:.1}.under{margin-top:12px;color:#595950;font-size:13px}
aside{border-top:1px solid;padding:14px 0;min-width:0}.headline{font-size:40px;line-height:1.15;margin:8px 0}#stats{color:#494941}#info{border-top:1px solid #cecec7;margin:20px 0;padding-top:16px}#info p{margin-top:9px}#info .k{padding-bottom:7px}#info .sub{padding-top:10px;line-height:1.7}.chips{display:grid;grid-template-columns:repeat(3,1fr);gap:6px;margin:10px 0 17px}.chips button{padding:6px 5px;border-radius:4px;font:13px ui-monospace,monospace}
.chips i{display:inline-block;border:1px solid #0001;width:10px;height:10px;border-radius:10px;margin-right:6px}
.reads{margin:15px 0}.reads div{display:flex;justify-content:space-between;padding:7px 0;font:13px ui-monospace,monospace;border-bottom:1px solid #d2d1ca}
button.link{border:none;background:none;border-radius:0;padding:4px 0;text-decoration:underline;text-underline-offset:4px;color:#1535ae}
.label{margin-bottom:10px}.under .tools{gap:20px}details{border-top:1px solid #333;margin-top:28px;padding:17px 0}
summary{cursor:pointer;font-weight:600}.columns{display:grid;grid-template-columns:repeat(3,1fr);gap:28px;margin-top:18px}.columns p{max-width:62ch;margin:9px 0}.columns h2{font-size:25px}.headnote{margin:10px 0;color:#585852}.showpair #art{flex-direction:row;align-items:start}.showpair{grid-template-columns:1fr}.showpair aside{display:grid;grid-template-columns:1fr 1fr 1fr;gap:30px}.showpair #info{margin:0;border:0;padding:0}.showpair .panel{max-width:calc(50% - 8px)}
@media(max-width:970px){.grid{grid-template-columns:1fr}aside,.showpair aside{display:grid;grid-template-columns:1fr 1fr;gap:22px}#info{grid-column:2;grid-row:1/3;border:0;margin:0;padding:0}.columns{grid-template-columns:1fr;gap:12px}.bar{margin:16px 0}.tools button{font-size:13px;padding:7px 11px}.showpair aside #info{grid-column:2;grid-row:1/3}.showpair #art{flex-direction:column}.showpair .panel{max-width:100%}}
@media(max-width:560px){aside,.showpair aside{display:block}#info,.showpair #info{padding:13px 0;margin:12px 0;border-top:1px solid #ccc}.top{gap:5px}.bar .tools button{padding:6px 10px;font-size:12px}.headline{font-size:32px}.k,.sub,.label{font-size:11px}}
@media print{.top,.bar,.under,details,aside{display:none}.grid{display:block}main{padding:0}svg g.dim{opacity:1}}
</style></head>
<body><main>
<div class="top"><span class="k">Art from Qubit &nbsp; / &nbsp; IBM Kingston</span><span class="sub">Douglas C. Youvan &nbsp; · &nbsp; 24 Dec 2026</span></div>
<div class="bar"><h1>The Flight of 52</h1><nav class="tools" aria-label="Measurement set">
<button data-mode="pooled">All shots</button><button data-mode="1">Block 1</button><button data-mode="2">Block 2</button><button data-mode="both">Compare</button><button data-mode="ideal">Zero errors</button></nav></div>
<div class="grid" id="grid">
<div><div id="art"></div><div class="under"><span id="hint">Click a mark to trace it to the counts.</span><div class="tools"><button class="link" id="vector">Save SVG</button><button class="link" id="csv">Save counts</button></div></div></div>
<aside><div><div class="k" id="tag"></div><div id="total" class="headline"></div><div id="stats"></div></div><section id="info" aria-live="polite"></section><div id="keys"></div></aside></div>
<details><summary>How the measurements draw the picture</summary><div class="columns">
<section><h2>The twelve fields</h2><p>Each physical qubit supplies eight counts. One count for each prepared three-bit word records how often only that qubit disagreed. Area before overlap is proportional to the single-bit mismatch rate. A block has half as many shots as the pooled image, so each mismatch carries twice the area.</p><p>Each of the other two bits supplies a coordinate. Among the mismatches, how often was that bit prepared as 0 versus 1? Each answer combines its rank across sites with its signed magnitude. Near ties can change the layout between blocks.</p></section>
<section><h2>Contour and color</h2><p>Eight counts shape eight points around each field. Neighboring points determine the cubic Bézier handles. The balance of upward and downward changes steers hue. A large odd-versus-even parity difference switches the field to ink. Relative strengths of the same contrasts decide when a ring appears and where its center falls.</p><p>Each group of three sites draws two connecting strokes. The same measurements can affect several features. Only the fields and multi-bit symbols contribute to the error total.</p></section>
<section><h2>Where the data end</h2><p>A star represents a multi-bit transition seen once in that group and view. A repeated transition gets one dot per observation. The bit patterns and a spacing rule place the symbols. There is no information about the order of events within a count.</p><p>These are calibration counts from one archived job. State preparation and readout can both contribute. Group 3 fell below 85% accuracy in both blocks. All its counts are retained. The zero-error view assigns every observation to its prepared word.</p></section>
</div><p class="headnote">The drawing rules were chosen after seeing the data. No hand-placed marks or random draws enter the print. The positions describe the drawing. They do not locate the qubits on the chip.</p></details>
</main>
<script>
const data=@@DATA@@;
const csv=@@CSV@@;
const $=id=>document.getElementById(id), n=x=>x.toLocaleString('en-US'), bits=x=>x.toString(2).padStart(3,'0');
let mode='pooled', current='pooled';
function clearMarks(){document.querySelectorAll('#art g').forEach(g=>g.classList.remove('dim'));document.querySelectorAll('.chips button').forEach(b=>b.setAttribute('aria-pressed','false'))}
function focusMarks(s,id){clearMarks();document.querySelectorAll('#art g').forEach(g=>g.classList.toggle('dim',id?g.id!==id:g.dataset.source!==s));document.querySelectorAll('.chips button').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.q===s)))}
function siteBlock(t,v){return '<div class="reads"><div><span>0 → 1</span><b>'+n(v.up)+'</b></div><div><span>1 → 0</span><b>'+n(v.down)+'</b></div><div><span>Share of single-bit area</span><b>'+(100*v.total/(t.errors-t.multi)).toFixed(2)+'%</b></div></div>'}
function info(src,mark=null){
 const t=data[current],v=t.sites.find(x=>'Q'+x.site===src);
 let h='';
 if(v){
  const title=mark?mark.kind:'field';
  h='<div class="k">Group '+v.group+' &nbsp; / &nbsp; '+title+'</div><h2>Qubit '+v.site+'</h2><p>'+n(v.total)+' outcomes changed only this bit.</p>'+siteBlock(t,v);
  if(mode==='both'){
   h+='<div class="sub">Single-bit changes by block</div><p>'+['1','2'].map(k=>'Block '+k+' &nbsp; '+n(data[k].sites.find(a=>a.site===v.site).total)).join('<br>')+'</p>';
  }else{
   h+='<div class="sub">By preparation, 000 through 111</div><p style="font-family:monospace">'+v.counts.map(n).join(' · ')+'</p>';
  }
 }else if(mark?.kind==='event'){
   const g=+src.slice(1),list=t.sites.filter(x=>x.group===g&&((mark.prepared^mark.observed)&(1<<x.bit))).map(x=>'Q'+x.site);
   const count=t.marks.filter(m=>m.source===src&&m.observed===mark.observed&&m.prepared===mark.prepared).length;
   h='<div class="k">'+src+' &nbsp; / &nbsp; '+(count===1?'Star':'Dot')+'</div><h2>'+bits(mark.prepared)+' → '+bits(mark.observed)+'</h2><p>'+list.join(' and ')+' changed together.</p><p>'+count+' '+(count===1?'occurrence in this view.':'occurrences in this view. Each gets a dot.')+'</p>';
 }else if(mark){
   const a=t.sites.filter(s=>s.group===+src.slice(1));
   h='<div class="k">Group stroke</div><h2>'+src+'</h2><p>'+mark.desc+'</p><p>'+(mark.kind==='bow'?'This taper links the highest and lowest single-bit totals.':'This curve passes through the three qubit centers in readout order.')+'</p><p>'+a.map(v=>'Q'+v.site+' &nbsp; '+n(v.total)).join('<br>')+'</p>';
 }
 if(mode==='both')h='<p class="sub">Selected in block '+current+'</p>'+h;
 $('info').innerHTML=h;
}
function overview(){
 clearMarks();
 const t=data[current];
 if(mode==='ideal'){$('info').innerHTML='<h2>A blank sheet</h2><p>In this control every prepared word is returned exactly. The same drawing function creates zero fields, strokes, rings, dots or stars.</p><p>An ideal measurement of a superposition can still be random. These checks used known basis states.</p>';return}
 const big=t.sites.reduce((a,b)=>a.total>b.total?a:b);
 info('Q'+big.site)
}
function draw(key){
 mode=key;current=key==='both'?'1':key;
 document.querySelectorAll('[data-mode]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.mode===key)));
 $('grid').classList.toggle('showpair',key==='both'); $('art').innerHTML='';
 for(let id of key==='both'?['1','2']:[key]){
  const t=data[id],p=document.createElement('div');
  p.className='panel';
  p.innerHTML=(key==='both'?'<div class="label"><b>Block '+id+'</b><span>'+n(t.errors)+' mismatches</span></div>':'')+t.svg.replace(/id="/g,'id="s'+id+'-');
  $('art').appendChild(p);
  p.onclick=e=>{current=id;const g=e.target.closest('g');if(!g){overview();return}
   const mark=t.marks.find(m=>'s'+id+'-'+m.id===g.id);
   const single=mark.kind==='event'||mark.source[0]==='G';
   focusMarks(mark.source,single?g.id:null);info(mark.source,mark)
  }
 }
 const t=data[current];
 $('tag').textContent=key==='both'?'Matched scales':key==='ideal'?'Hypothetical control':key==='pooled'?'All four groups':'Block '+key;
 $('total').textContent=key==='both'?'Two blocks':n(t.errors)+' mismatches';
 $('stats').textContent=key==='both'?'24,576 shots each. Choose a qubit to isolate it in both drawings.':n(t.shots)+' shots · '+n(t.errors-t.multi)+' single-bit · '+t.multi+' multi-bit';
 $('hint').textContent=key==='ideal'?'All observations match the prepared words.':"Click a mark to inspect it. Click the paper to reset.";
 $('vector').textContent=key==='both'?'Save selected block':'Save SVG';
 $('keys').innerHTML=t.sites.length?'<div class="sub">Isolate a qubit</div><div class="chips">'+t.sites.map(v=>'<button data-q="Q'+v.site+'"><i style="background:'+v.color+'"></i>Q'+v.site+'</button>').join('')+'</div><button class="link" id="reset">Show every mark</button>':'';
 if($('reset'))$('reset').onclick=overview;
 document.querySelectorAll('[data-q]').forEach(b=>b.onclick=()=>{focusMarks(b.dataset.q);info(b.dataset.q)});
 overview()
}
function save(text,type,name){
 let a=document.createElement('a');a.href=URL.createObjectURL(new Blob([text],{type}));a.download=name;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),2000)
}
$('vector').onclick=()=>save(data[current].svg,'image/svg+xml',data[current].filename);
$('csv').onclick=()=>save(csv,'text/csv','calibration.csv');
document.querySelectorAll('[data-mode]').forEach(b=>b.onclick=()=>draw(b.dataset.mode));
draw('pooled')
</script></body></html>
'''

if __name__=='__main__':
    source=Path(__file__).with_name('calibration.csv')
    build(source.read_bytes().decode(),source.with_name('rendered'))
