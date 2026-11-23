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
  var start=fromHash();
  if(start<0){ try{ start=parseInt(localStorage.getItem('swslide'),10)||0; }catch(e){ start=0; } }
  fit();
  go(start);
  window.onhashchange=function(){ var x=fromHash(); if(x>=0) go(x); };
})();
