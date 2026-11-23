(function(){
  var deck=document.getElementById('deck'), nav=document.getElementById('nav'),
      slides=deck.querySelectorAll('.slide'), links=nav.querySelectorAll('a'), cur=-1, i;

  function fit(){
    var k, s, size;
    for(k=0;k<slides.length;k++){
      s=slides[k];
      size=22;
      s.style.fontSize=size+'px';
      while(size>11 && (s.scrollHeight>s.clientHeight+1 || s.scrollWidth>s.clientWidth+1)){
        size-=0.5;
        s.style.fontSize=size+'px';
      }
    }
  }

  function mark(idx){
    if(idx===cur) return;
    cur=idx;
    for(var j=0;j<links.length;j++){ links[j].className=(links[j].className.replace(/\s*on\b/,'')+(j===idx?' on':'')); }
    try{localStorage.setItem('swslide',String(idx));}catch(e){}
  }

  function go(idx){
    if(idx<0||idx>=slides.length) return;
    deck.scrollLeft=idx*deck.clientWidth;
    mark(idx);
  }

  var pending=false;
  deck.addEventListener('scroll',function(){
    if(pending) return; pending=true;
    setTimeout(function(){
      pending=false;
      mark(Math.round(deck.scrollLeft/deck.clientWidth));
    },60);
  },false);

  for(i=0;i<links.length;i++){
    links[i].onclick=function(e){ e.preventDefault(); go(parseInt(this.getAttribute('data-i'),10)); return false; };
  }

  function relayout(){ fit(); var c=cur; cur=-1; go(c<0?0:c); }
  window.addEventListener('resize',function(){ setTimeout(relayout,150); },false);
  window.addEventListener('orientationchange',function(){ setTimeout(relayout,300); },false);

  function fromHash(){
    var h=(location.hash||'').replace('#',''), j;
    if(!h) return -1;
    for(j=0;j<slides.length;j++){ if(slides[j].getAttribute('data-g')===h) return j; }
    return -1;
  }
  /* ---- characters screen ---- */
  var root=document.getElementById('root'), s2=document.getElementById('s2'),
      cl=document.querySelectorAll('#clist a'), cds=document.querySelectorAll('#cview .cd'), ccur=-1;
  function fitCd(el){
    var size=26;
    el.style.fontSize=size+'px';
    while(size>11 && (el.scrollHeight>el.clientHeight+1 || el.scrollWidth>el.clientWidth+1)){
      size-=0.5; el.style.fontSize=size+'px';
    }
  }
  function showChar(n){
    if(n<0||n>=cds.length) return;
    for(var k=0;k<cds.length;k++){
      cds[k].className='cd'+(k===n?' on':'');
      cl[k].className=(k===n?'on':'');
    }
    fitCd(cds[n]);
    ccur=n;
    try{localStorage.setItem('swchar',String(n));}catch(e){}
  }
  for(i=0;i<cl.length;i++){
    (function(n){ cl[n].onclick=function(e){ e.preventDefault(); showChar(n); return false; }; })(i);
  }
  function toScreen(n){ root.scrollTop=n*root.clientHeight; }
  document.getElementById('godown').onclick=function(e){ e.preventDefault(); toScreen(1); return false; };
  document.getElementById('goup').onclick=function(e){ e.preventDefault(); toScreen(0); return false; };
  var c0=0; try{ c0=parseInt(localStorage.getItem('swchar'),10)||0; }catch(e){}
  showChar(c0);
  window.addEventListener('resize',function(){ setTimeout(function(){ if(ccur>=0) fitCd(cds[ccur]); },200); },false);

  var start=fromHash();
  if(start<0){ try{ start=parseInt(localStorage.getItem('swslide'),10)||0; }catch(e){ start=0; } }
  fit();
  go(start);
  window.onhashchange=function(){ var h=(location.hash||'').replace('#',''); if(h==='chars'){toScreen(1);return;} if(h==='tables'){toScreen(0);return;} var x=fromHash(); if(x>=0) go(x); };
  if((location.hash||'')==='#chars') toScreen(1);
})();
