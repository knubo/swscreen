(function(){
  var deck=document.getElementById('deck'), nav=document.getElementById('nav'),
      dotsEl=document.getElementById('dots'),
      slides=deck.querySelectorAll('.slide'), links=nav.querySelectorAll('a'), dots=[], cur=-1, i;

  for(i=0;i<slides.length;i++){
    var d=document.createElement('i'); dotsEl.appendChild(d); dots.push(d);
  }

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
    var g=slides[idx].getAttribute('data-g'), j;
    for(j=0;j<links.length;j++){ links[j].className=(links[j].getAttribute('data-t')===g)?'on':''; }
    for(j=0;j<dots.length;j++){ dots[j].className=(j===idx)?'on':''; }
    try{localStorage.setItem('swslide',String(idx));}catch(e){}
  }

  function go(idx){
    if(idx<0||idx>=slides.length) return;
    deck.scrollLeft=idx*deck.clientWidth;
    mark(idx);
  }

  function firstOf(g){
    for(var j=0;j<slides.length;j++){ if(slides[j].getAttribute('data-g')===g) return j; }
    return 0;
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
    links[i].onclick=function(e){ e.preventDefault(); go(firstOf(this.getAttribute('data-t'))); return false; };
  }
  for(i=0;i<dots.length;i++){
    (function(n){ dots[n].onclick=function(){go(n);}; })(i);
  }

  function relayout(){ fit(); var c=cur; cur=-1; go(c<0?0:c); }
  window.addEventListener('resize',function(){ setTimeout(relayout,150); },false);
  window.addEventListener('orientationchange',function(){ setTimeout(relayout,300); },false);

  var start=0, h=(location.hash||'').replace('#','');
  if(h){ start=firstOf(h); }
  else { try{ start=parseInt(localStorage.getItem('swslide'),10)||0; }catch(e){} }
  fit();
  go(start);
  window.onhashchange=function(){ var x=(location.hash||'').replace('#',''); if(x) go(firstOf(x)); };
})();
