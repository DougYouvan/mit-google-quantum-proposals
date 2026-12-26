'use strict';

// Shared Bézier rules from the two standalone HTML files.
// Each entry is a two-character word in Q105, Q104 order.
// The closed final interval and the elliptical projection are artistic choices.
module.exports = function pen(raw) {
  if (!Array.isArray(raw) || !raw.length || raw.some(s => !['00','01','10','11'].includes(s))) {
    throw new TypeError('Supply an array of two-bit strings.');
  }

  const ink='#100f12',pap='#fcf6e8',blue='#0e35c8',red='#ee3021',gold='#ffbd00';
  const vec={'00':[1,0],'11':[-1,0],'10':[0,1],'01':[0,-1]}, N=raw.length;
  function take(i=0,j=13) {
   let w=raw.slice()
   if(i==-1)w.reverse()
   else if(i>0)[w[i-1],w[j-1]]=[w[j-1],w[i-1]]
   return w
  }
  function measure(w){
   let x=0,y=0,area=0,walk=[[0,0]],runs=[],turns=[],bins={'00':0,'11':0,'10':0,'01':0};
   for(let i=0;i<w.length;i++){
    const s=w[i], [a,b]=vec[s]
    bins[s]++;area+=x*b;
    if(b){
     turns.push({i:i+1,x,y,b,area,code:s})
    }
    x+=a;y+=b;walk.push([x,y])
   }
   turns.forEach((l,j)=>{
    const r=turns[(j+1)%turns.length]
    const matched= r.i>l.i?w.slice(l.i,r.i-1):w.slice(l.i).concat(w.slice(0,r.i-1))
    const n=matched.length,z=matched.filter(s=>s=='00').length,o=n-z;
    const changes=matched.reduce((a,m,k)=>a+(k>0&&m!==matched[k-1]?1:0),0)
    const extreme=matched.reduce(({max,min,x},q)=>{x+=vec[q][0];return {max:Math.max(x,max),min:Math.min(x,min),x}}, {max:0,min:0,x:0})
    runs.push({l,r,z,o,n,changes,span:extreme.max-extreme.min})
   })
   return {w,walk,turns,runs,bins,area,x,y}
  }
  const fmt=n=>+n.toFixed(3),p=(x,y)=>fmt(x)+','+fmt(y), pt=v=>p(...v);
  const path=(s,f='none',sw=2,sc=ink)=>'<path d="'+s+'" fill="'+f+'" stroke="'+sc+'" stroke-width="'+fmt(sw)+'"/>'
  const dot=(x,y,r,f=ink,sw=0)=>'<circle cx="'+fmt(x)+'" cy="'+fmt(y)+'" r="'+fmt(r)+'" fill="'+f+'" stroke="'+ink+'" stroke-width="'+fmt(sw)+'"/>'
  const at=(x,y,a,s)=>'<g transform="translate('+pt([x,y])+') rotate('+fmt(a)+')">'+s+'</g>'
  const frame=(x,y,w,h,s)=>'<svg xmlns="http://www.w3.org/2000/svg" viewBox="'+[x,y,w,h].join(' ')+'" width="'+w+'" height="'+h+'" stroke-linecap="round" stroke-linejoin="round"><rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" fill="'+pap+'"/>'+s+'</svg>'
  function proj(t) {
   const a=t.i*2*Math.PI/N
   return [t.x*26-184*Math.sin(a), -(t.y+t.b*.5)*110+140*Math.cos(a)]
  }
  function draw(g,k=N,live=false,paint=true) {
   let skin='',lines='',dots='',eyes='',points=[],bounds=[],trail='';
   for(let m of g.runs){
    const {l,r,n,z,o,changes,span}=m;
    const [x,y]=proj(l),[xx,yy]=proj(r);
    const a=Math.atan2(yy-y,xx-x),deg=a*180/Math.PI,D=Math.hypot(yy-y,xx-x), e=Math.sqrt(n);
    points.push([x,y]); bounds.push([x,y,24]);
    const end=r.i<l.i?N:r.i, done=k>=end;
    const L=2.3*n+2*span,H=2.35*e+1.5*changes,T=H*(z-o)/(n||1)
    const f=z>o?blue:z<o?red:gold;
    const b=10*l.b*(span+1),d=4*r.b*e;
    const title='After #'+l.i+' until #'+r.i+' · '+z+' east, '+o+' west · '+changes+' switches';
    if(n){
     const ux=(xx+x)/2-Math.sin(a)*H*l.b,uy=(yy+y)/2+Math.cos(a)*H*l.b
     const leaf='M'+p(-L,0)+'C'+p(-L,-H*.87)+' '+p(L*.35,-1.6*H+T)+' '+p(L,0)+'C'+p(.6*L,H*.64)+' '+p(-L*.9,2*H+T)+' '+p(-L,0)+'Z';
     bounds.push([ux,uy,L+4,H*1.52+4,a]);
     if(done) skin+='<g><title>'+title+'</title>'+at(ux,uy,deg, path(leaf,paint?f:'none',2.4))+'</g>'
    }
    const line='M0 0 C'+p(D*.45,b)+' '+p(D*.8,-d)+' '+p(D,0);
    const tail=' C'+p(.79*D,-d)+' '+p(.35*D,b+e*l.b*4)+' 0,0Z'
    if(done) lines+='<g><title>'+title+'</title>'+at(x,y,deg,path(line+tail,ink,1.35))+'</g>'
    const u=3+(done?e*1.7:0);
    if(k>=l.i) dots+='<g><title>Shot '+l.i+' · '+l.code+' · x = '+l.x+' · signed contribution '+l.b*l.x+'</title>'+dot(x,y,u,l.b<0?pap:ink,2.6)+(l.b<0?dot(x,y,u*.45):'')+'</g>'
    if(n){
     let h=span*7+13, S=''
     const rays=Math.round(Math.sqrt(changes))+1;
     for(let j=0;j<rays;j++){
      const t=j*Math.PI/rays,dx=Math.cos(t),dy=Math.sin(t);
      const len=j?0.6*h:h
      S+=path('M'+p(-len*dx,-len*dy)+'L'+p(len*dx,len*dy),'none',1.7)
     }

     const gx=(x+xx)/2+Math.sin(a)*(H+42)*l.b,gy=(y+yy)/2-Math.cos(a)*(H+42)*l.b;
     bounds.push([gx,gy,h+3]);
     if(done)eyes+='<g><title>'+title+' · horizontal range '+span+'</title>'+at(gx,gy,deg+changes,S)+'</g>'
    }
   }

   let lo=-750,hi=430,top=-467,bottom=407;
   for(let [x,y,u,v,a] of bounds){
    let w=v?Math.abs(Math.cos(a))*u+Math.abs(Math.sin(a))*v:u;
    let h=v?Math.abs(Math.sin(a))*u+Math.abs(Math.cos(a))*v:u;
    lo=Math.min(lo,x-w-28);hi=Math.max(hi,x+w+28);top=Math.min(top,y-h-28);bottom=Math.max(bottom,y+h+28)
   }
   let zoom=Math.max((hi-lo)/1180,(bottom-top)/874)
   if(live&&k>0&&k<N) {
    const pos=i=>proj({x:g.walk[i][0],y:g.walk[i][1],i,b:0})
    let start=0;
    for(const t of g.turns)if(t.i<=k)start=t.i;
    let d='M'+pt(pos(start));
    for(let i=start+1;i<=k;i++)d+='L'+pt(pos(i));
    trail=path(d,'none',2.25,ink)+dot(...pos(k),6.5,paint?gold:pap,2);
   }
   return frame(fmt((lo+hi-1180*zoom)/2),fmt((top+bottom-874*zoom)/2),fmt(1180*zoom),fmt(874*zoom),skin+lines+eyes+dots+trail)
  }

  return { measure, draw, take };
};
