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

  var st=load();
  var box=document.getElementById('screens'), scrs=box.children, dim=document.getElementById('dim');
  var screen=1;   /* 0 profiles, 1 tables, 2 characters */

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

  function tap(a){
    if(!a) return;
    if(a.hasAttribute('data-go')) go(parseInt(a.getAttribute('data-go'),10),true);
    else if(a.hasAttribute('data-t')) setTheme(a.getAttribute('data-t'));
    else if(a.hasAttribute('data-b')) setBright(a.getAttribute('data-b'));
    else if(a.hasAttribute('data-i') && books[screen]) page(books[screen],parseInt(a.getAttribute('data-i'),10),true);
  }

  /* ---- one gesture handler for mouse/pointer and for EdgeTouch */
  var g=null, H=1, W=1;
  function down(x,y,target){
    var a=target && target.closest ? target.closest('a') : null, b=books[screen];
    H=window.innerHeight||1;
    g={x:x, y:y, a:a, dir:null, b:b, inMain:!!(b && target && b.main.contains(target))};
    if(b) W=b.main.getBoundingClientRect().width||1;
    if(a) a.className+=' down';
  }
  function move(x,y){
    if(!g) return;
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
    var dx=x-g.x, dy=y-g.y, gg=g;
    g=null;
    if(gg.a) gg.a.className=gg.a.className.replace(/\s*\bdown\b/,'');
    if(gg.dir==='v'){
      box.className='';
      go(Math.abs(dy)>Math.min(90,H*0.12) ? screen+(dy<0?1:-1) : screen, true);
    } else if(gg.dir==='h' && gg.inMain){
      gg.b.track.className='track';
      page(gg.b, Math.abs(dx)>Math.min(90,W*0.04) ? gg.b.cur+(dx<0?1:-1) : gg.b.cur, true);
    } else if(!gg.dir){
      tap(gg.a);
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
  var start=hm ? parseInt(hm[1],10) : (st.screen===undefined ? 1 : st.screen);
  if(hm && hm[2] && books[start]) books[start].cur=parseInt(hm[2],10);
  go(start,false);
})();
