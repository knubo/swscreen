/* Xeneon Edge: three screens stacked vertically (profiles / tables / characters).
   Swipe up/down anywhere to change screen, swipe left/right on the content to change
   page, or tap the menu. Input comes from the mouse/pointer, or from EdgeTouch
   (window.edgeTouch), which sends the touch panel's touches here without moving the
   mouse cursor. */
(function(){
  var KEY='sw-edge';
  function load(){ try{ return JSON.parse(localStorage.getItem(KEY)||'{}')||{}; }catch(e){ return {}; } }
  function save(){ try{ localStorage.setItem(KEY,JSON.stringify(st)); }catch(e){} }

  function fit(el,start){
    var r=el.getBoundingClientRect(), size=start;
    if(!r.height||!r.width) return;
    el.style.fontSize=size+'px';
    while(size>11 && (el.scrollHeight>r.height+1 || el.scrollWidth>r.width+1)){
      size-=0.5; el.style.fontSize=size+'px';
    }
  }

  /* ---- NPC and ship cards: one skill / item per line, name left, code right */
  function pieces(s){
    var out=[], cur='', depth=0, i, c;
    function push(sep){ cur=cur.replace(/^\s+|\s+$/g,''); if(!cur) return;
      /* "tether, 5 m (+2D ...)" belongs to the previous item */
      if(sep===',' && out.length && /^\d/.test(cur)) out[out.length-1]+=', '+cur; else out.push(cur);
      cur=''; }
    var sep=null;
    for(i=0;i<s.length;i++){
      c=s.charAt(i);
      if(c==='(') depth++; else if(c===')') depth--;
      if(depth===0 && c===',' && s.charAt(i+1)===' '){ push(sep); sep=','; continue; }
      if(depth===0 && s.substr(i,3)===' \u00b7 '){ push(sep); sep='.'; i+=2; continue; }
      cur+=c;
    }
    push(sep);
    return out;
  }
  function esc(t){ return t.replace(/&/g,'&amp;').replace(/</g,'&lt;'); }
  function line(t){
    t=t.charAt(0).toUpperCase()+t.slice(1);
    var m=/^(.+?)\s+([0-9][0-9D+\-\/.,]*)(\s*\(.*\))?$/.exec(t);
    if(!m) return '<div class="li"><span>'+esc(t)+'</span></div>';
    return '<div class="li"><span>'+esc(m[1])+(m[3]?' <small>'+esc(m[3].replace(/^\s+/,''))+'</small>':'')+'</span><i></i><b>'+esc(m[2])+'</b></div>';
  }
  var tds=document.querySelectorAll('.hero table.stat td, .ship table.stat tr:not(.lbl):not(.val) td'), n;
  for(n=0;n<tds.length;n++){
    var txt=tds[n].textContent.replace(/\s+/g,' ').replace(/^\s+|\s+$/g,'');
    if(!txt) continue;
    var ps=pieces(txt), html='';
    for(var q=0;q<ps.length;q++) html+=line(ps[q]);
    tds[n].innerHTML=html;
  }

  /* ---- tap an NPC or ship card for a big view; tap outside it to close */
  var zoom=document.getElementById('zoom'), zbox=zoom.querySelector('.zbox');
  function openZoom(card){
    var c=card.cloneNode(true);
    c.style.fontSize='';
    zbox.innerHTML='';
    zbox.appendChild(c);
    zoom.className='on'+(card.className.indexOf('hero')>=0?' npc':' ship');
    fit(c,44);
  }
  function closeZoom(){ clearTimeout(glideTimer); calc=null; fpOpen=null; zoom.className=''; zbox.innerHTML=''; zbox.style.transition=''; zbox.style.transform=''; zbox.style.opacity=''; }
  /* drag the popup with the finger; let go far enough and it flies off in that direction */
  function base(){ return zoom.className.indexOf('ship')>=0 ? 'translateX(-50%) ' : ''; }
  function dragZoom(dx,dy){
    zbox.style.transition='none';
    zbox.style.transform=base()+'translate('+dx+'px,'+dy+'px)';
    zbox.style.opacity=String(Math.max(0.3,1-Math.sqrt(dx*dx+dy*dy)/700));
  }
  function releaseZoom(dx,dy){
    var d=Math.sqrt(dx*dx+dy*dy);
    zbox.style.transition='transform .22s ease-out, opacity .22s ease-out';
    if(d>80){
      var k=1600/d;
      zbox.style.transform=base()+'translate('+(dx*k)+'px,'+(dy*k)+'px)';
      zbox.style.opacity='0';
      setTimeout(closeZoom,220);
    } else {
      zbox.style.transform=base();
      zbox.style.opacity='';
    }
  }

  /* ---- travel calculator: tap a distance on the Distances slide.
     Fuel: 1 cell entering hyperspace (leaving is free), 1 cell per started HOURS_PER_CELL hours.
     Difficulty: standard journey 15, +1 per hour saved, -1 per extra hour taken. */
  var DIST=/*DIST*/null, MULTS=[0.5,1,2,4,8], HOURS_PER_CELL=4, BASE_DIFF=15;
  function canon(n){ n=String(n).replace('*',''); return n==='Corellian'?'Corellia':n; }
  var maps=[], ti, r, c;
  for(ti=0;DIST && ti<DIST.length;ti++){
    var T=DIST[ti], m={unit:T.unit, places:[], d:{}};
    var addp=function(m,p){ if(p && m.places.indexOf(p)<0) m.places.push(p); };
    for(r=0;r<T.rows.length;r++) addp(m,canon(T.rows[r]));
    for(c=1;c<T.cols.length;c++) addp(m,canon(T.cols[c]));
    for(r=0;r<T.cells.length;r++) for(c=1;c<T.cells[r].length;c++){
      var v=T.cells[r][c];
      if(typeof v==='number'){ var a=canon(T.rows[r]), b=canon(T.cols[c]); m.d[a+'|'+b]=v; m.d[b+'|'+a]=v; }
    }
    maps.push(m);
  }
  var calc=null;
  function num(x){ return Math.round(x*10)/10; }
  function fmtH(h){
    if(h<24) return num(h)+' h';
    var d=Math.floor(h/24), rest=num(h-d*24);
    return d+' d'+(rest?' '+rest+' h':'');
  }
  function calcBase(){
    var m=calc.m, dist=m.d[m.places[calc.from]+'|'+m.places[calc.to]];
    return dist===undefined ? null : dist*(m.unit==='d'?24:1)*calc.mult;
  }
  function openCalc(t,a,b){
    var m=maps[t];
    calc={m:m, from:Math.max(0,m.places.indexOf(a)), to:Math.max(0,m.places.indexOf(b)), mult:st.mult||2, dt:0};
    var mu='', k;
    for(k=0;k<MULTS.length;k++) mu+='<a href="#" data-mu="'+MULTS[k]+'">&times;'+(MULTS[k]===0.5?'&frac12;':MULTS[k])+'</a>';
    zbox.innerHTML='<div class="card calcc"><h3>Hyperspace travel <span>'+(m.unit==='d'?'Gazetteer, standard journey in days':'Minos Cluster, hours at &times;1')+'</span></h3>'+
      '<div class="cb">'+
      '<div class="ccol"><div class="lbl">From</div><div class="wheel" data-w="from"></div></div>'+
      '<div class="arrow">&rarr;</div>'+
      '<div class="ccol"><div class="lbl">To</div><div class="wheel" data-w="to"></div></div>'+
      '<div class="ccol"><div class="lbl">Hyperdrive</div><div class="mults">'+mu+'</div><div class="lbl">Standard travel time</div><div class="big" id="cbase"></div><div class="small" id="cbasex"></div></div>'+
      '<div class="ccol"><div class="lbl">Time in hyperspace</div><div class="wheel" data-w="time"></div>'+
        '<div class="tbtns"><a href="#" data-dt="-24">&minus;1 d</a><a href="#" data-dt="-1">&minus;1 h</a><a href="#" data-dt="0">Standard</a><a href="#" data-dt="1">+1 h</a><a href="#" data-dt="24">+1 d</a></div></div>'+
      '<div class="ccol res"><div class="lbl">Power cells</div><div class="huge" id="ccells"></div><div class="small" id="cbreak"></div>'+
        '<div class="lbl">Astrogation</div><div class="big" id="cdiff"></div><div class="small" id="cdiffx"></div></div>'+
      '</div></div>';
    zoom.className='on calc';
    renderCalc();
    sizeWheels();
  }
  /* wheels: 7 rows of equal height in a strip (.wi) that follows the finger */
  function wheelHtml(items,cur){
    var h='<div class="wi">', o;
    for(o=-3;o<=3;o++){ var it=items(cur+o); h+='<div class="w'+Math.abs(o)+'" data-o="'+o+'">'+(it===null?'&nbsp;':esc(String(it)))+'</div>'; }
    return h+'</div>';
  }
  function wheelEl(name){ return zbox.querySelector('[data-w="'+name+'"]'); }
  function rowH(name){ var w=wheelEl(name); return w ? (w.getBoundingClientRect().height/5)||40 : 40; }
  function sizeWheels(){
    var ws=zbox.querySelectorAll('.wheel'), k;
    for(k=0;k<ws.length;k++) ws[k].style.setProperty('--rh',(ws[k].getBoundingClientRect().height/5||40)+'px');
  }
  function wheelOffset(name,px,anim){
    var w=wheelEl(name), wi=w && w.querySelector('.wi');
    if(!wi) return;
    wi.style.transition=anim?'transform .2s ease-out':'none';
    wi.style.transform='translateY('+px+'px)';
  }
  var glideTimer=null;
  function glide(name,n){
    /* keep rolling after a fast flick, slowing down */
    clearTimeout(glideTimer);
    var dir=n<0?-1:1, total=Math.abs(n), i=0;
    function tick(){
      if(!calc || i>=total) return;
      i++; wheelStep(name,dir);
      var f=i/total;
      glideTimer=setTimeout(tick,18+180*f*f);
    }
    tick();
  }
  function renderCalc(){
    if(calc.kind==='barg') return renderBarg();
    if(calc.kind==='cargo') return renderCargo();
    var m=calc.m, L=m.places.length, q=function(id){ return zbox.querySelector(id); };
    var name=function(i){ return m.places[((i%L)+L)%L]; };
    q('[data-w="from"]').innerHTML=wheelHtml(name,calc.from);
    q('[data-w="to"]').innerHTML=wheelHtml(name,calc.to);
    var ms=zbox.querySelectorAll('[data-mu]'), k;
    for(k=0;k<ms.length;k++) ms[k].className=(parseFloat(ms[k].getAttribute('data-mu'))===calc.mult?'on':'');
    var baseH=calcBase();
    if(baseH===null){
      q('#cbase').innerHTML=calc.from===calc.to?'Same place':'No distance in the table';
      q('#cbasex').innerHTML=''; q('[data-w="time"]').innerHTML=''; q('#ccells').innerHTML='&ndash;';
      q('#cbreak').innerHTML=''; q('#cdiff').innerHTML='&ndash;'; q('#cdiffx').innerHTML='';
      return;
    }
    if(baseH+calc.dt<1) calc.dt=Math.ceil(1-baseH);
    var hours=baseH+calc.dt;
    q('#cbase').innerHTML=esc(fmtH(baseH));
    q('#cbasex').innerHTML=baseH>=24?num(baseH)+' hours':'';
    q('[data-w="time"]').innerHTML=wheelHtml(function(i){ var h=baseH+i; return h<1?null:fmtH(h); }, calc.dt);
    var per=Math.ceil(hours/HOURS_PER_CELL);
    q('#ccells').innerHTML=String(1+per);
    q('#cbreak').innerHTML='1 to enter + '+per+' (1 per '+HOURS_PER_CELL+' h in '+esc(fmtH(hours))+')';
    var diff=Math.max(1,BASE_DIFF-calc.dt);
    q('#cdiff').innerHTML=String(diff);
    q('#cdiffx').innerHTML=calc.dt<0?'Standard 15, +'+(-calc.dt)+' for '+(-calc.dt)+' h saved':calc.dt>0?'Standard 15, &minus;'+calc.dt+' for '+calc.dt+' h extra':'Standard journey';
  }
  function wheelStep(w,k){
    if(!k) return;
    if(calc.kind==='barg'){ calc.fi=Math.max(0,Math.min(FIND.length-1,calc.fi+k)); renderBarg(); return; }
    var L=calc.m.places.length;
    if(w==='from'){ calc.from=((calc.from+k)%L+L)%L; calc.dt=0; }
    else if(w==='to'){ calc.to=((calc.to+k)%L+L)%L; calc.dt=0; }
    else calc.dt+=k;
    renderCalc();
  }
  function calcTap(a){
    if(calc.kind==='barg') return bargTap(a);
    if(calc.kind==='cargo') return cargoTap(a);
    if(a.hasAttribute('data-mu')){ calc.mult=parseFloat(a.getAttribute('data-mu')); st.mult=calc.mult; save(); calc.dt=0; }
    else if(a.hasAttribute('data-dt')){ var v=parseInt(a.getAttribute('data-dt'),10); calc.dt=v?calc.dt+v:0; }
    renderCalc();
  }
  /* bargain calculator (tap a percentage in the Bargain table):
     price = base price x finding rate (Supply/Demand roll, 90-110 %) x bargain result */
  var FIND=[90,95,100,105,110];
  function money(n){ return String(Math.round(n)).replace(/\B(?=(\d{3})+(?!\d))/g,','); }
  function pctText(p){ return p===0?'Even':(p>0?'+':'&minus;')+Math.abs(p)+'%'; }
  function openBarg(p){
    calc={kind:'barg', rolled:p, bg:p, fi:2, base:''};
    var keys=['7','8','9','4','5','6','1','2','3','C','0','&#9003;'], kh='', fb='', k;
    for(k=0;k<keys.length;k++) kh+='<a href="#" data-k="'+(keys[k]==='&#9003;'?'B':keys[k])+'">'+keys[k]+'</a>';
    for(k=0;k<FIND.length;k++) fb+='<a href="#" data-f="'+k+'">'+FIND[k]+'</a>';
    zbox.innerHTML='<div class="card calcc barg"><h3>Bargain <span>Base price &times; finding rate &times; bargain result</span></h3>'+
      '<div class="cb">'+
      '<div class="ccol keyc"><div class="lbl">Base price</div><div class="disp" id="bbase"></div><div class="keys">'+kh+'</div></div>'+
      '<div class="ccol"><div class="lbl">Finding rate (supply / demand roll)</div><div class="wheel" data-w="pct"></div>'+
        '<div class="tbtns">'+fb+'</div></div>'+
      '<div class="ccol bgc"><div class="lbl">Bargain roll</div><div class="huge2" id="bbg"></div><div class="small" id="bbgx"></div>'+
        '<div class="tbtns"><a href="#" data-g="-2">&minus;2%</a><a href="#" data-g="R" id="brol">Rolled</a><a href="#" data-g="2">+2%</a></div></div>'+
      '<div class="ccol res"><div class="lbl">To pay</div><div class="huge" id="bpay"></div><div class="small" id="bbreak"></div></div>'+
      '</div></div>';
    zoom.className='on calc';
    renderBarg();
    sizeWheels();
  }
  function renderBarg(){
    var q=function(id){ return zbox.querySelector(id); }, f=FIND[calc.fi], bg=calc.bg, base=parseInt(calc.base||'0',10), k;
    q('[data-w="pct"]').innerHTML=wheelHtml(function(i){ return i<0||i>=FIND.length?null:FIND[i]+' %'; }, calc.fi);
    var fs=zbox.querySelectorAll('[data-f]');
    for(k=0;k<fs.length;k++) fs[k].className=(+fs[k].getAttribute('data-f')===calc.fi?'on':'');
    q('#bbase').innerHTML=calc.base?money(base)+' <small>cr</small>':'<span class="ph">type the base price</span>';
    q('#bbg').innerHTML=pctText(bg);
    q('#bbgx').innerHTML=(100+bg)+' %'+(bg===calc.rolled?' &middot; as rolled':' &middot; rolled '+pctText(calc.rolled));
    q('#brol').className=bg===calc.rolled?'on':'';
    var pay=Math.round(base*f/100*(100+bg)/100), tot=f*(100+bg)/100;
    q('#bpay').innerHTML=calc.base?money(pay):'&ndash;';
    q('#bbreak').innerHTML=(calc.base?money(base)+' &times; ':'')+f+' % &times; '+(100+bg)+' % = '+(Math.round(tot*10)/10)+' %'+(calc.base?'':' of the base price');
  }
  function bargTap(a){
    var k=a.getAttribute('data-k'), fv=a.getAttribute('data-f'), gv=a.getAttribute('data-g');
    if(k==='C') calc.base='';
    else if(k==='B') calc.base=calc.base.slice(0,-1);
    else if(k!==null){ if(calc.base.length<9 && !(calc.base===''&&k==='0')) calc.base+=k; }
    else if(fv!==null) calc.fi=+fv;
    else if(gv!==null) calc.bg=gv==='R'?calc.rolled:Math.max(-10,Math.min(10,calc.bg+parseInt(gv,10)));
    renderBarg();
  }
  /* cargo calculator (tap a level/price cell in the Supply & demand table):
     type tons to get the price, or a budget to get how many tons it buys */
  var LUX=/*LUX*/null || [], LEVEL={VH:'Very high',H:'High',M:'Moderate',L:'Low',VL:'Very low'};
  var FINDING={VH:'Very Easy',H:'Easy',M:'Moderate',L:'Difficult',VL:'Very Difficult'};
  function cargoCell(t){
    var td=t && t.closest ? t.closest('td.num') : null, card=td && td.closest('.card'), h=card && card.querySelector('h3');
    if(!h || h.textContent.indexOf('Supply & demand')!==0) return false;
    var m=/^(VL|L|M|H|VH)\/(\d+)(%?)$/.exec(td.textContent.replace(/\s/g,''));
    if(!m) return false;
    var tr=td.parentNode, col=Array.prototype.indexOf.call(tr.children,td), g=tr.previousElementSibling;
    while(g && !/\bgrp\b/.test(g.className)) g=g.previousElementSibling;
    var th=card.querySelectorAll('thead th')[col];
    calc={kind:'cargo', good:g?g.textContent:'', side:tr.children[0].textContent, world:th?th.textContent:'', lvl:m[1],
          price:m[3]?0:+m[2], pct:m[3]?+m[2]:0, lux:0, mode:'t', val:'', barg:0, pick:false, br:'', sr:''};
    var keys=['7','8','9','4','5','6','1','2','3','.','0','&#9003;'], kh='', k, lx='';
    for(k=0;k<keys.length;k++) kh+='<a href="#" data-k="'+(keys[k]==='&#9003;'?'B':keys[k])+'">'+keys[k]+'</a>';
    if(calc.pct) for(k=0;k<LUX.length;k++) lx+='<a href="#" data-lx="'+k+'">'+esc(LUX[k][0])+'</a>';
    var buy=calc.side==='Supply', bp='', bt=document.querySelector('.bargain table');
    if(bt){
      bt=bt.cloneNode(true);
      var cells=bt.querySelectorAll('tbody td'), hs=bt.querySelectorAll('thead th'), cc, tr2, v, mm, ci;
      for(k=0;k<cells.length;k++){
        cc=cells[k]; v=cc.textContent.replace(/\s/g,''); mm=/^([+\-\u2212])(\d+)%$/.exec(v);
        if(v!=='Even' && !mm) continue;
        tr2=cc.parentNode; ci=Array.prototype.indexOf.call(tr2.children,cc);
        cc.innerHTML='<a href="#" data-bv="'+(v==='Even'?0:(mm[1]==='+'?1:-1)*parseInt(mm[2],10))+'" data-br="'+esc(tr2.children[0].textContent)+'" data-sr="'+esc(hs[ci]?hs[ci].textContent:'')+'">'+esc(cc.textContent)+'</a>';
      }
      bp=bt.outerHTML;
    }
    zbox.innerHTML='<div class="card calcc barg cargo"><h3>'+(buy?'Buy cargo':'Sell cargo')+' <span>'+esc(calc.good)+' &middot; '+esc(calc.side)+' &middot; '+esc(calc.world)+' world</span></h3>'+
      '<div class="cb">'+
      '<div class="ccol"><div class="lbl">'+(buy?'Supply':'Demand')+' level</div><div class="big">'+LEVEL[calc.lvl]+'</div>'+
        '<div class="small">'+(buy?'Finding cargo':'Finding a buyer')+': '+FINDING[calc.lvl]+'</div>'+
        (calc.pct?'<div class="lbl">Good ('+calc.pct+' % of base price)</div><div class="tbtns lxs">'+lx+'</div>':'')+
        '<div class="lbl">Price per ton</div><div class="huge2" id="gppt"></div><div class="small" id="gorig"></div>'+
        '<div class="tbtns bgb"><a href="#" data-bp="1" id="gbb"></a></div></div>'+
      '<div class="ccol keyc"><div class="tbtns modes"><a href="#" data-md="t">Tons</a><a href="#" data-md="c">Credits</a><a href="#" class="clr" data-k="C">Clear</a></div>'+
        '<div class="disp" id="gdisp"></div><div class="keys">'+kh+'</div></div>'+
      '<div class="ccol res"><div class="lbl" id="glbl"></div><div class="huge" id="gres"></div><div class="small" id="gbreak"></div>'+
        '<div class="lbl" id="glbl2"></div><div class="big" id="gres2"></div></div>'+
      '</div><div class="gpick" id="gpick"><div class="lbl">Tap the result: buyer\'s roll &darr; against seller\'s roll &rarr;</div><div class="pk">'+bp+'</div></div></div>';
    zoom.className='on calc';
    renderCargo();
    return true;
  }
  function bargLabel(b){ return b===0?'Even':(b>0?'+':'\u2212')+Math.abs(b)+' %'; }
  /* supply/demand level as % of base price (supply: plenty = cheap; demand: eager buyers = dear) */
  var SUPPCT={VH:90,H:95,M:100,L:105,VL:110}, DEMPCT={VH:110,H:105,M:100,L:95,VL:90};
  function cargoPct(){ return calc.pct || (calc.side==='Supply'?SUPPCT:DEMPCT)[calc.lvl]; }
  function cargoBase(){ return calc.pct ? (LUX[calc.lux]?LUX[calc.lux][1]:0) : Math.round(calc.price*100/cargoPct()); }
  function cargoPrice(){ return Math.round(cargoBase()*cargoPct()/100*(100+calc.barg)/100); }
  /* numbers with up to d decimals and thousands separators: 12,345.5 */
  function dec(x,d){
    var p=Math.pow(10,d), r=Math.round(x*p)/p, i=Math.floor(r), f=String(Math.round((r-i)*p));
    while(f.length<d) f='0'+f; f=f.replace(/0+$/,'');
    return money(i)+(f?'.'+f:'');
  }
  function renderCargo(){
    var q=function(id){ return zbox.querySelector(id); }, ppt=cargoPrice(), v=parseFloat(calc.val||'0')||0, buy=calc.side==='Supply', k;
    var ls=zbox.querySelectorAll('[data-lx]'), ms=zbox.querySelectorAll('[data-md]');
    for(k=0;k<ls.length;k++) ls[k].className=(+ls[k].getAttribute('data-lx')===calc.lux?'on':'');
    for(k=0;k<ms.length;k++) ms[k].className=(ms[k].getAttribute('data-md')===calc.mode?'on':'');
    q('#gppt').innerHTML=money(ppt)+' <small>cr</small>';
    q('#gorig').innerHTML='Base '+money(cargoBase())+' cr &times; '+cargoPct()+' % ('+LEVEL[calc.lvl].toLowerCase()+' '+calc.side.toLowerCase()+')'+
      (calc.br?' &times; '+(100+calc.barg)+' % (bargain: buyer '+esc(calc.br)+', seller '+esc(calc.sr)+')':'');
    q('#gbb').innerHTML=calc.br?'Bargain: '+bargLabel(calc.barg)+' &middot; change':'Bargain roll\u2026';
    q('#gbb').className=calc.br?'on':'';
    q('#gpick').className='gpick'+(calc.pick?' on':'');
    var bv=zbox.querySelectorAll('[data-bv]');
    for(k=0;k<bv.length;k++) bv[k].className=(bv[k].getAttribute('data-br')===calc.br && bv[k].getAttribute('data-sr')===calc.sr?'on':'');
    var shown=calc.val?(calc.mode==='t'?dec(Math.floor(v),0)+(calc.val.indexOf('.')>=0?'.'+calc.val.split('.')[1]:''):money(v)):'';
    q('#glbl2').innerHTML=''; q('#gres2').innerHTML='';
    if(calc.mode==='t'){
      q('#gdisp').innerHTML=calc.val?shown+' <small>tons</small>':'<span class="ph">type the number of tons</span>';
      q('#glbl').innerHTML=buy?'Total to pay':'Total you get';
      q('#gres').innerHTML=calc.val?money(v*ppt):'&ndash;';
      q('#gbreak').innerHTML=calc.val?dec(v,2)+' t &times; '+money(ppt)+' cr':'';
    } else {
      var tons=ppt?v/ppt:0;
      q('#gdisp').innerHTML=calc.val?shown+' <small>cr</small>':'<span class="ph">type the credits '+(buy?'to spend':'wanted')+'</span>';
      q('#glbl').innerHTML=buy?'Tons you can buy':'Tons to sell';
      q('#gres').innerHTML=calc.val?dec(tons,2)+' <small>t</small>':'&ndash;';
      q('#gbreak').innerHTML=calc.val?money(v)+' cr &divide; '+money(ppt)+' cr per ton':'';
    }
  }
  function cargoTap(a){
    var k=a.getAttribute('data-k'), md=a.getAttribute('data-md'), lx=a.getAttribute('data-lx'), bv=a.getAttribute('data-bv');
    if(a.getAttribute('data-bp')){ calc.pick=true; renderCargo(); return; }
    if(bv!==null){ calc.barg=+bv; calc.br=a.getAttribute('data-br'); calc.sr=a.getAttribute('data-sr'); calc.pick=false; renderCargo(); return; }
    if(k==='C') calc.val='';
    else if(k==='B') calc.val=calc.val.slice(0,-1);
    else if(k==='.'){ if(calc.mode==='t' && calc.val.indexOf('.')<0) calc.val=(calc.val||'0')+'.'; }
    else if(k!==null){
      var fr=calc.val.split('.')[1];
      if(calc.val.length<10 && !(calc.val===''&&k==='0') && !(fr!==undefined && fr.length>=2)) calc.val+=k;
    }
    else if(md!==null){ if(md!==calc.mode){ calc.mode=md; calc.val=''; } }
    else if(lx!==null) calc.lux=+lx;
    renderCargo();
  }
  function bargainCell(t){
    var td=t && t.closest ? t.closest('td.num') : null;
    if(!td || !td.closest('.bargain')) return false;
    var v=td.textContent.replace(/\s/g,''), m=/^([+\-\u2212])(\d+)%$/.exec(v), p;
    if(v==='Even') p=0; else if(m) p=(m[1]==='+'?1:-1)*parseInt(m[2],10); else return false;
    openBarg(p);
    return true;
  }
  function distanceCell(t){
    var td=t && t.closest ? t.closest('td.num') : null;
    if(!td || !maps.length) return false;
    var slide=td.closest('.slide');
    if(!slide || slide.getAttribute('data-l')!=='Distances') return false;
    var cards=slide.querySelectorAll('.card'), card=td.closest('.card'), k, ti=-1;
    for(k=0;k<cards.length;k++) if(cards[k]===card) ti=k;
    if(ti<0 || ti>=DIST.length || !/^\d+$/.test(td.textContent.replace(/\s/g,''))) return false;
    var tr=td.parentNode, row=Array.prototype.indexOf.call(tr.parentNode.children,tr), col=Array.prototype.indexOf.call(tr.children,td);
    openCalc(ti, canon(DIST[ti].rows[row]), canon(DIST[ti].cols[col]));
    return true;
  }

  var st=load();
  var box=document.getElementById('screens'), scrs=box.children, dim=document.getElementById('dim');
  var screen=3;   /* 0 profiles, 1 Force powers, 2 skills, 3 tables, 4 NPC damage, 5 characters */

  /* ---- pages within the tables and characters screens */
  var books=[];
  for(var s=0;s<scrs.length;s++){
    var tr=scrs[s].querySelector('.track');
    if(!tr){ books.push(null); continue; }
    books.push({key:'p'+s, track:tr, items:tr.children, links:scrs[s].querySelectorAll('.side a[data-i]'),
                dots:scrs[s].querySelector('.dots'), main:scrs[s].querySelector('.main'), cur:0, fitted:{}});
  }

  function page(b,i,animate){
    var n=b.items.length;
    if(i<0) i=0; if(i>n-1) i=n-1;
    b.cur=i;
    if(!animate) b.track.className='track drag';
    b.track.style.transform='translateX('+(-100*i)+'%)';
    if(!animate){ b.track.offsetWidth; b.track.className='track'; }
    for(var k=0;k<b.links.length;k++) b.links[k].className=b.links[k].className.replace(/\s*\bon\b/,'')+(k===i?' on':'');
    if(!b.fitted[i] && b.main.getBoundingClientRect().width){ fit(b.items[i],34); b.fitted[i]=true; }
    b.dots.innerHTML=(i+1)+' / '+n;
    st[b.key]=i; save();
  }

  function go(n,animate){
    if(n<0) n=0; if(n>scrs.length-1) n=scrs.length-1;
    screen=n;
    if(!animate) box.className='drag';
    box.style.transform='translateY('+(-100*n)+'%)';
    if(!animate){ box.offsetWidth; box.className=''; }
    if(books[n]) page(books[n],books[n].cur,false);
    st.screen=n; save();
  }

  for(s=0;s<scrs.length;s++) scrs[s].style.top=(100*s)+'%';

  /* ---- profiles */
  var themes=document.querySelectorAll('.th'), levels=document.querySelectorAll('.br');
  function mark(list,attr,val){ for(var k=0;k<list.length;k++) list[k].className=list[k].className.replace(/\s*\bon\b/,'')+(list[k].getAttribute(attr)===String(val)?' on':''); }
  function setTheme(t){ document.documentElement.setAttribute('data-theme',t); st.theme=t; mark(themes,'data-t',t); save(); }
  function setBright(b){ b=parseInt(b,10)||100; dim.style.opacity=String((100-b)/100); st.bright=b; mark(levels,'data-b',b); save(); }

  /* ---- damage tracker: each figure is H(ealthy) W(ounded) M(ortally wounded) D(ead).
     Pages: heroes (from the portrait folder), squads of 50, a boss with 10 minions, misc counters of 50. */
  var DMG=/*DMG*/null || {pages:['sq1'],heroes:[]};
  var ROW=10, rstTimer=null, QUAD='HWMD';
  var SIZE={heroes:Math.max(1,DMG.heroes.length), boss:11};
  var nscr=document.querySelector('.npcscr'), grid=nscr.querySelector('.grid'), tally=nscr.querySelector('.tally');
  var sqLinks=nscr.querySelectorAll('[data-sq]'), rst=nscr.querySelector('[data-rs]');
  function pkey(i){ return DMG.pages[i]; }
  function psize(i){ return SIZE[pkey(i)]||50; }
  function blank(n){ return new Array(n+1).join('H'); }
  if(!st.dmg) st.dmg={};
  if(st.sqs){ if(st.sqs[0]) st.dmg.sq1=st.sqs[0]; if(st.sqs[1]) st.dmg.sq2=st.sqs[1]; delete st.sqs; delete st.sq; }
  for(var z=0;z<DMG.pages.length;z++){ var zk=pkey(z), zn=psize(z), zs=st.dmg[zk]||''; st.dmg[zk]=(zs+blank(zn)).slice(0,zn); }
  var sq=Math.min(st.dpage||0,DMG.pages.length-1);
  function counts(str){ var c={H:0,W:0,M:0,D:0}, i; for(i=0;i<str.length;i++) c[str.charAt(i)]++; return c; }
  function tile(i,c,label,cls){
    var h='<div class="ntile s'+c+(cls?' '+cls:'')+'"><i>'+label+'</i>', qn, L;
    for(qn=0;qn<4;qn++){ L=QUAD.charAt(qn); h+='<a href="#" class="q'+(L===c?' on':'')+'" data-n="'+i+'" data-s="'+L+'">'+L+'</a>'; }
    return h+'</div>';
  }
  function renderNpc(){
    var k=pkey(sq), str=st.dmg[k], n=str.length, h='', r, i, c;
    grid.className='grid g-'+k.replace(/\d+$/,'');
    if(k==='heroes'){
      /* two rows of portraits; tiles keep the picture's shape and leave the rest of the row free */
      var per=Math.ceil(DMG.heroes.length/2);
      if(!DMG.heroes.length) h+='<p class="empty">No portraits found in ~/Documents/StarWars/chars</p>';
      for(r=0;r<2 && r*per<DMG.heroes.length;r++){
        h+='<div class="nrow">';
        for(i=r*per;i<Math.min(DMG.heroes.length,r*per+per);i++) h+=tile(i,str.charAt(i),'<span class="pf pf'+i+'"></span><em>'+esc(DMG.heroes[i])+'</em>','hero');
        h+='</div>';
      }
    } else if(k==='boss'){
      h='<div class="bossw">'+tile(0,str.charAt(0),'<em>Boss</em>','boss')+'<div class="mins">';
      for(r=0;r<2;r++){ h+='<div class="nrow">'; for(i=1+r*5;i<6+r*5;i++) h+=tile(i,str.charAt(i),String(i)); h+='</div>'; }
      h+='</div></div>';
    } else {
      for(r=0;r<n/ROW;r++){ h+='<div class="nrow">'; for(i=r*ROW;i<r*ROW+ROW;i++) h+=tile(i,str.charAt(i),String(i+1)); h+='</div>'; }
    }
    grid.innerHTML=h;
    c=counts(str);
    tally.innerHTML='<span class="tH">Healthy <b>'+c.H+'</b></span><span class="tW">Wounded <b>'+c.W+'</b></span><span class="tM">Mortally wounded <b>'+c.M+'</b></span><span class="tD">Dead <b>'+c.D+'</b></span>'+
      '<span class="up">Standing <b>'+(c.H+c.W)+'</b> / '+n+'</span>';
    for(i=0;i<sqLinks.length;i++){
      var ci=counts(st.dmg[pkey(i)]), touched=ci.H<psize(i);
      sqLinks[i].className='sq'+(i===sq?' on':'');
      sqLinks[i].querySelector('small').innerHTML=touched?(ci.H+ci.W)+' standing':'';
    }
    rst.className='rst'; rst.innerHTML='Reset page';
  }
  function setNpc(i,v){ var k=pkey(sq), str=st.dmg[k]; st.dmg[k]=str.slice(0,i)+v+str.slice(i+1); }
  function npcTap(a){
    if(a.hasAttribute('data-n')) setNpc(+a.getAttribute('data-n'), a.getAttribute('data-s'));
    else if(a.hasAttribute('data-sq')){ sq=+a.getAttribute('data-sq'); st.dpage=sq; }
    else if(a.hasAttribute('data-rs')){
      if(rst.className.indexOf('arm')<0){
        rst.className='rst arm'; rst.innerHTML='Tap again to reset';
        clearTimeout(rstTimer); rstTimer=setTimeout(function(){ rst.className='rst'; rst.innerHTML='Reset page'; },3000);
        return true;
      }
      clearTimeout(rstTimer); st.dmg[pkey(sq)]=blank(psize(sq));
    } else return false;
    save(); renderNpc(); return true;
  }
  renderNpc();

  /* ---- Force powers: the character's known powers on top, every power below.
     Tap a name for the full text, tap the box to mark it known. Remembered between starts. */
  var FP=/*FP*/null || [], fpOpen=null;
  var FP_DEFAULT=['Concentration','Life Detection','Receptive Telepathy','Affect Mind','Telekinesis','Life Sense','Enhance Attribute'];
  var fscr=document.querySelector('.fpscr'), fpk=fscr.querySelector('.fpk'), fpl=fscr.querySelector('.fpl');
  if(!st.fp) st.fp=FP_DEFAULT.slice();
  function fpKnown(n){ return st.fp.indexOf(n)>=0; }
  function fpIdx(n){ for(var i=0;i<FP.length;i++) if(FP[i].name===n) return i; return -1; }
  function fpShort(e){ return e.fields.Control?'C':''; }
  function renderFp(){
    var h='<h2>Known powers <span>tap a power for its text</span></h2><div class="fkt">', i, k=0;
    for(i=0;i<FP.length;i++) if(fpKnown(FP[i].name)){ k++;
      h+='<a href="#" class="fk" data-fo="'+i+'"><b>'+esc(FP[i].name)+'</b><small>'+esc(FP[i].group)+'</small></a>'; }
    if(!k) h+='<p class="empty">No powers marked. Tick the boxes below.</p>';
    fpk.innerHTML=h+'</div>';
    var cols=[['Control'],['Sense'],['Alter','Control + Sense','Sense + Alter'],['Control + Alter','Control + Sense + Alter'],['Dark side']], c, g;
    h='';
    for(c=0;c<cols.length;c++){
      h+='<div class="fc">';
      for(g=0;g<cols[c].length;g++){
        h+='<h3>'+esc(cols[c][g])+'</h3>';
        for(i=0;i<FP.length;i++) if(FP[i].group===cols[c][g]){
          var on=fpKnown(FP[i].name);
          h+='<div class="fr'+(on?' on':'')+'"><a href="#" class="fx" data-ft="'+i+'">'+(on?'&#10003;':'')+'</a><a href="#" class="fn" data-fo="'+i+'">'+esc(FP[i].name)+'</a></div>';
        }
      }
      h+='</div>';
    }
    fpl.innerHTML=h;
  }
  function fpToggle(i){
    var n=FP[i].name, j=st.fp.indexOf(n);
    if(j>=0) st.fp.splice(j,1); else st.fp.push(n);
    save(); renderFp();
  }
  function openFp(i){
    var e=FP[i], f=e.fields, h='', k, keys=['Control','Sense','Alter','Required','Time to use'];
    fpOpen=i;
    for(k=0;k<keys.length;k++) if(f[keys[k]]) h+='<tr><th>'+(keys[k]==='Required'?'Required powers':keys[k]==='Time to use'?'Time to use':keys[k]+' difficulty')+'</th><td>'+esc(f[keys[k]])+'</td></tr>';
    var body='';
    for(k=0;k<e.text.length;k++){
      var t=esc(e.text[k]).replace(/^(Example|Note|Warning):/,'<b>$1:</b>');
      body+='<p'+(/^<b>Example/.test(t)?' class="ex"':'')+'>'+t+'</p>';
    }
    zbox.innerHTML='<div class="card fpc"><h3>'+esc(e.name)+' <span>'+esc(e.group)+'</span>'+
      '<a href="#" class="fpt'+(fpKnown(e.name)?' on':'')+'" data-fk="'+i+'">'+(fpKnown(e.name)?'&#10003; Known':'+ Mark as known')+'</a></h3>'+
      '<div class="fpb"><table class="fpf">'+h+'</table><div class="fpx">'+body+'</div></div></div>';
    zoom.className='on fp';
    /* shrink until the two text columns and the difficulty table fit */
    var c=zbox.querySelector('.fpc'), x=c.querySelector('.fpx'), t=c.querySelector('.fpf'), b=c.querySelector('.fpb'), size=46;
    c.style.fontSize=size+'px';
    while(size>12 && (x.scrollWidth>x.clientWidth+1 || t.offsetHeight>b.clientHeight)){ size-=0.5; c.style.fontSize=size+'px'; }
  }
  function fpTap(a){
    if(a.hasAttribute('data-fk')){ fpToggle(+a.getAttribute('data-fk')); var on=fpKnown(FP[fpOpen].name); a.className='fpt'+(on?' on':''); a.innerHTML=on?'&#10003; Known':'+ Mark as known'; }
  }
  renderFp();

  function tap(a){
    if(!a) return;
    if(a.hasAttribute('data-fo')){ openFp(+a.getAttribute('data-fo')); return; }
    if(a.hasAttribute('data-ft')){ fpToggle(+a.getAttribute('data-ft')); return; }
    if(nscr.contains(a) && npcTap(a)) return;
    if(a.hasAttribute('data-go')) go(parseInt(a.getAttribute('data-go'),10),true);
    else if(a.hasAttribute('data-t')) setTheme(a.getAttribute('data-t'));
    else if(a.hasAttribute('data-b')) setBright(a.getAttribute('data-b'));
    else if(a.hasAttribute('data-i') && books[screen]) page(books[screen],parseInt(a.getAttribute('data-i'),10),true);
  }

  /* ---- one gesture handler for mouse/pointer and for EdgeTouch */
  var g=null, H=1, W=1;
  function down(x,y,target){
    if(zoom.className){
      var wh=calc && target && target.closest ? target.closest('.wheel') : null;
      g={zoom:true, x:x, y:y, t:target, wheel:wh?wh.getAttribute('data-w'):null, steps:0, hist:[[Date.now(),y]]};
      if(g.wheel){ clearTimeout(glideTimer); g.rh=rowH(g.wheel); }
      /* Force power text: press and hold to magnify, like the skills screen */
      var fb=fpOpen!==null ? zbox.querySelector('.fpb') : (!calc ? zbox.querySelector('.card') : null);
      if(fb && fb.contains(target)) holdLens(g, fb);
      return;
    }
    var a=target && target.closest ? target.closest('a') : null, b=books[screen];
    H=window.innerHeight||1;
    g={x:x, y:y, a:a, t:target, dir:null, b:b, inMain:!!(b && target && b.main.contains(target))};
    if(b) W=b.main.getBoundingClientRect().width||1;
    if(a) a.className+=' down';
    /* skills screen: press and hold to magnify where the finger is; slide to pan, let go to return */
    if(skl && skl.parentNode.contains(target)) holdLens(g, skl);
    /* character sheets: the same press-and-hold magnifier */
    var cd=target && target.closest ? target.closest('.cd') : null;
    if(cd) holdLens(g, cd);
  }
  var skl=document.querySelector('.sklscr .skl');
  /* press and hold to magnify an element around the finger; slide to pan, let go to return */
  function holdLens(hg, el){
    hg.lens=el;
    hg.holdT=setTimeout(function(){ if(g!==hg) return; hg.hold=true; hg.box=el.getBoundingClientRect(); loupe(hg.x,hg.y); el.className+=' zoomed'; },280);
  }
  function loupe(x,y){
    var el=g.lens;
    /* use the box measured before zooming: the zoomed element's own box is already enlarged */
    var r=g.box;
    var ox=Math.max(0,Math.min(r.width,x-r.left)), oy=Math.max(0,Math.min(r.height,y-r.top));
    el.style.transformOrigin=ox+'px '+oy+'px';
  }
  function move(x,y){
    if(!g) return;
    if(g.hold){ loupe(x,y); return; }
    if(g.holdT && (Math.abs(x-g.x)>12 || Math.abs(y-g.y)>12)){ clearTimeout(g.holdT); g.holdT=null; }
    if(g.zoom && g.wheel){
      /* finger up = next place / more time; the strip follows the finger between steps */
      var wdy=y-g.y, k=-Math.round(wdy/g.rh);
      if(k!==g.steps){ wheelStep(g.wheel,k-g.steps); g.steps=k; }
      wheelOffset(g.wheel, wdy+k*g.rh, false);
      if(Math.abs(wdy)>8) g.moved=true;
      g.hist.push([Date.now(),y]); if(g.hist.length>8) g.hist.shift();
      return;
    }
    if(g.zoom){
      var zx=x-g.x, zy=y-g.y;
      if(g.moved || Math.abs(zx)>12 || Math.abs(zy)>12){ g.moved=true; dragZoom(zx,zy); }
      return;
    }
    var dx=x-g.x, dy=y-g.y;
    if(!g.dir && (Math.abs(dx)>14 || Math.abs(dy)>14)) g.dir=Math.abs(dy)>Math.abs(dx)?'v':'h';
    if(g.dir==='v'){
      box.className='drag';
      var edge=(screen===0&&dy>0)||(screen===scrs.length-1&&dy<0);
      box.style.transform='translateY(calc('+(-100*screen)+'% + '+(edge?dy/4:dy)+'px))';
    } else if(g.dir==='h' && g.inMain){
      g.b.track.className='track drag';
      g.b.track.style.transform='translateX(calc('+(-100*g.b.cur)+'% + '+dx+'px))';
    }
  }
  function up(x,y){
    if(!g) return;
    if(g.holdT) clearTimeout(g.holdT);
    if(g.hold){ g.lens.className=g.lens.className.replace(/\s*\bzoomed\b/,''); if(g.a) g.a.className=g.a.className.replace(/\s*\bdown\b/,''); g=null; return; }
    var dx=x-g.x, dy=y-g.y, gg=g;
    g=null;
    if(gg.zoom && gg.wheel){
      if(!gg.moved){
        var it=gg.t && gg.t.closest ? gg.t.closest('[data-o]') : null;
        if(it) wheelStep(gg.wheel,parseInt(it.getAttribute('data-o'),10));
        return;
      }
      /* snap to the nearest row, then glide on if it was a flick */
      var now=Date.now(), h0=gg.hist[0], hk;
      for(hk=gg.hist.length-1;hk>=0;hk--){ if(now-gg.hist[hk][0]>=70){ h0=gg.hist[hk]; break; } }
      var v=(y-h0[1])/Math.max(16,now-h0[0]);           /* px per ms */
      wheelOffset(gg.wheel, 0, true);
      if(Math.abs(v)>0.6){
        var extra=Math.round(-v*220/gg.rh), cap=gg.wheel==='time'?72:gg.wheel==='pct'?4:12;
        glide(gg.wheel, Math.max(-cap,Math.min(cap,extra)));
      }
      return;
    }
    if(gg.zoom){
      var za=(calc||fpOpen) && !gg.moved && gg.t && gg.t.closest ? gg.t.closest('.zbox a') : null;
      if(za){ if(calc) calcTap(za); else fpTap(za); return; }
      if(gg.moved) releaseZoom(dx,dy);
      else if(!(gg.t && zbox.contains(gg.t))) closeZoom();
      return;
    }
    if(gg.a) gg.a.className=gg.a.className.replace(/\s*\bdown\b/,'');
    if(gg.dir==='v'){
      box.className='';
      go(Math.abs(dy)>Math.min(90,H*0.12) ? screen+(dy<0?1:-1) : screen, true);
    } else if(gg.dir==='h' && gg.inMain){
      gg.b.track.className='track';
      page(gg.b, Math.abs(dx)>Math.min(90,W*0.04) ? gg.b.cur+(dx<0?1:-1) : gg.b.cur, true);
    } else if(!gg.dir){
      if(!gg.a && (distanceCell(gg.t) || bargainCell(gg.t) || cargoCell(gg.t))) return;
      var card=!gg.a && gg.t && gg.t.closest ? gg.t.closest('.main .hero:not(.ntile), .main .ship') : null;
      if(card) openZoom(card); else tap(gg.a);
    }
  }

  window.edgeTouch=function(phase,x,y){
    if(phase==='down') down(x,y,document.elementFromPoint(x,y));
    else if(phase==='move') move(x,y);
    else up(x,y);
  };

  document.addEventListener('pointerdown',function(e){ e.preventDefault(); down(e.clientX,e.clientY,e.target); },false);
  document.addEventListener('pointermove',function(e){ move(e.clientX,e.clientY); },false);
  document.addEventListener('pointerup',function(e){ up(e.clientX,e.clientY); },false);
  document.addEventListener('pointercancel',function(){ if(g) up(g.x,g.y); },false);
  document.addEventListener('click',function(e){ e.preventDefault(); },true);
  document.addEventListener('keydown',function(e){
    if(e.key==='Escape'){ closeZoom(); return; }
    var b=books[screen];
    if(e.key==='ArrowRight' && b) page(b,b.cur+1,true);
    else if(e.key==='ArrowLeft' && b) page(b,b.cur-1,true);
    else if(e.key==='ArrowDown') go(screen+1,true);
    else if(e.key==='ArrowUp') go(screen-1,true);
  },false);

  var rt=null;
  window.addEventListener('resize',function(){ clearTimeout(rt); rt=setTimeout(function(){
    for(var k=0;k<books.length;k++) if(books[k]) books[k].fitted={};
    go(screen,false);
  },150); },false);

  setTheme(st.theme||document.documentElement.getAttribute('data-theme'));
  setBright(st.bright||document.documentElement.getAttribute('data-bright'));
  for(s=0;s<books.length;s++) if(books[s]) books[s].cur=parseInt(st[books[s].key],10)||0;
  var hm=/^#(\d)(?:-(\d+))?$/.exec(location.hash||'');  /* for testing: edge.html#1-5 = tables page 5 */
  var start=hm ? parseInt(hm[1],10) : (st.screen===undefined ? 3 : st.screen);
  if(hm && hm[2] && books[start]) books[start].cur=parseInt(hm[2],10);
  go(start,false);
})();
