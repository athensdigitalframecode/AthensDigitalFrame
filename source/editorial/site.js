(function(){
var d=document,h=d.documentElement,EN=h.lang==='en';
h.classList.remove('nojs');h.classList.add('js');
/* mobile menu */
var bt=d.getElementById('burger'),sh=d.getElementById('sheet');
function menu(o){bt.setAttribute('aria-expanded',o);sh.classList.toggle('open',o);d.body.classList.toggle('lock',o);bt.setAttribute('aria-label',o?(EN?'Close menu':'Κλείσιμο μενού'):(EN?'Open menu':'Άνοιγμα μενού'))}
if(bt){bt.addEventListener('click',function(){menu(bt.getAttribute('aria-expanded')!=='true')});
 sh.addEventListener('click',function(e){if(e.target.closest('a'))menu(false)});
 d.addEventListener('keydown',function(e){if(e.key==='Escape'&&sh.classList.contains('open')){menu(false);bt.focus()}});
 var mq=matchMedia('(min-width:1280px)'),wide=function(e){if(e.matches)menu(false)};mq.addEventListener?mq.addEventListener('change',wide):mq.addListener(wide)}
/* section headings rise word by word as they come into view (plain-text headings only; the label keeps them whole for screen readers) */
if(!matchMedia('(prefers-reduced-motion:reduce)').matches)[].forEach.call(d.querySelectorAll('.rv .h2'),function(h){if(h.childElementCount)return;var s=h.textContent.trim();h.setAttribute('aria-label',s);
 h.innerHTML=s.split(/\s+/).map(function(w,i){return '<span class="w" aria-hidden="true" style="--i:'+i+'">'+w.replace(/&/g,'&amp;').replace(/</g,'&lt;')+'</span>'}).join(' ')});
/* reveal */
var rv=[].slice.call(d.querySelectorAll('.rv,.reveal-img'));
if('IntersectionObserver' in window){var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}})},{rootMargin:'0px 0px 12% 0px',threshold:0});rv.forEach(function(n){io.observe(n)})}else rv.forEach(function(n){n.classList.add('in')});
/* process tabs + animated steps */
var panels=[].slice.call(d.querySelectorAll('.panel'));
[].forEach.call(d.querySelectorAll('[role=tablist]'),function(l){var tabs=[].slice.call(l.querySelectorAll('[role=tab]'));   /* each tab set switches only its own panels */
function pick(t){tabs.forEach(function(x){x.setAttribute('aria-selected',x===t);d.getElementById(x.getAttribute('aria-controls')).hidden=x!==t});anim()}
tabs.forEach(function(t,i){t.addEventListener('click',function(){pick(t)});t.addEventListener('keydown',function(e){var n=e.key==='ArrowRight'?i+1:e.key==='ArrowLeft'?i-1:null;if(n===null)return;n=(n+tabs.length)%tabs.length;tabs[n].focus();pick(tabs[n]);e.preventDefault()})});});
/* steps follow the scroll: the line fills and each step lights as the reader moves through the section (all lit under reduced motion) */
var still=matchMedia('(prefers-reduced-motion:reduce)').matches,sq=false;
function anim(){sq=false;var p=panels.filter(function(x){return !x.hidden})[0],s=p&&p.querySelector('.steps');if(!s)return;var r=s.getBoundingClientRect(),v=innerHeight,k=still?1:Math.max(0,Math.min(1,(v*.85-r.top)/(v*.5)));
 s.style.setProperty('--p',k.toFixed(3));[].forEach.call(s.children,function(l,n,a){l.classList.toggle('on',k>=n/(a.length-1)-.001)})}
addEventListener('scroll',function(){if(!sq){sq=true;requestAnimationFrame(anim)}},{passive:true});
anim();
/* contact form: honest hand-off to WhatsApp / email (no backend) */
var f=d.getElementById('leadform');
if(f){var WA='306981862732',MAIL='athens.digitalframe@gmail.com';
 var T=EN?{n:'Please add your full name.',b:'Please add your business name.',c:'Please enter a valid email address.',p:'Please enter a valid phone number (at least 8 digits).',busy:'Preparing…',sendLbl:f.querySelector('[type=submit]').textContent,
  okwa:'WhatsApp opened with your message. Press send there: we receive nothing until you do.',okml:'Your email app opened with your message. Press send there: we receive nothing until you do.',
  block:'Your browser blocked the window. Open WhatsApp manually:',fix:'Please fix the highlighted fields.',hi:'Hello! I would like a free demo.',nm:'Name',bz:'Business',ct:'Category',pm:'Preferred contact',nt:'Note',call:'Phone call',subj:'Free demo request'}
 :{n:'Γράψε το ονοματεπώνυμό σου.',b:'Γράψε το όνομα της επιχείρησής σου.',c:'Γράψε ένα έγκυρο email.',p:'Γράψε ένα έγκυρο τηλέφωνο (τουλάχιστον 8 ψηφία).',busy:'Ετοιμάζεται…',sendLbl:f.querySelector('[type=submit]').textContent,
  okwa:'Άνοιξε το WhatsApp με το μήνυμά σου. Πάτα αποστολή εκεί: δεν λαμβάνουμε τίποτα μέχρι να το κάνεις.',okml:'Άνοιξε η εφαρμογή email με το μήνυμά σου. Πάτα αποστολή εκεί: δεν λαμβάνουμε τίποτα μέχρι να το κάνεις.',
  block:'Ο browser μπλόκαρε το παράθυρο. Άνοιξε το WhatsApp χειροκίνητα:',fix:'Διόρθωσε τα επισημασμένα πεδία.',hi:'Γεια σας! Θέλω ένα δωρεάν demo.',nm:'Όνομα',bz:'Επιχείρηση',ct:'Κατηγορία',pm:'Προτιμώμενη επικοινωνία',nt:'Σημείωση',call:'Τηλεφωνική κλήση',subj:'Αίτημα για δωρεάν demo'};
 var st=f.querySelector('.status'),btn=f.querySelector('[type=submit]'),lbl=btn.querySelector('.bl')||btn,mail=d.getElementById('lf-mail');
 var $=function(id){return d.getElementById(id)};
 function method(){return f.querySelector('input[name=m]:checked').value}
 f.addEventListener('change',function(e){if(e.target.name==='m'){var v=method(),c=$('lf-c');c.type=v==='email'?'email':'tel';c.setAttribute('inputmode',v==='email'?'email':'tel');c.autocomplete=v==='email'?'email':'tel';
  $('lf-c-l').textContent=v==='email'?(EN?'Email':'Email'):(EN?'Phone number':'Τηλέφωνο')}});
 function setE(id,msg){var i=$(id),e=$(id+'-e');if(msg){i.setAttribute('aria-invalid','true');e.textContent=msg}else{i.removeAttribute('aria-invalid');e.textContent=''}return !msg}
 function val(){var ok=true,v=method(),c=$('lf-c').value.trim();
  ok=setE('lf-n',$('lf-n').value.trim().length<2?T.n:'')&ok;
  ok=setE('lf-b',$('lf-b').value.trim().length<2?T.b:'')&ok;
  ok=setE('lf-c',v==='email'?(/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(c)?'':T.c):(c.replace(/\D/g,'').length<8?T.p:''))&ok;
  if(!ok){st.hidden=false;st.className='status bad';st.textContent=T.fix;var bad=f.querySelector('[aria-invalid=true]');if(bad)bad.focus()}return ok}
 function msg(){var v=method(),cat=$('lf-k').value,note=$('lf-d').value.trim();
  return T.hi+'\n'+T.nm+': '+$('lf-n').value.trim()+'\n'+T.bz+': '+$('lf-b').value.trim()+(cat?'\n'+T.ct+': '+cat:'')+'\n'+T.pm+': '+(v==='phone'?T.call:v==='email'?'Email':'WhatsApp')+' ('+$('lf-c').value.trim()+')'+(note?'\n'+T.nt+': '+note:'')}
 function ev(n){if(window.va){try{window.va('event',{name:n})}catch(x){}}}
 function go(kind){if(!val())return;btn.disabled=true;btn.setAttribute('aria-busy','true');lbl.textContent=T.busy;st.hidden=true;
  var m=msg();setTimeout(function(){
   if(kind==='mail'){ev('form_email');location.href='mailto:'+MAIL+'?subject='+encodeURIComponent(T.subj)+'&body='+encodeURIComponent(m);st.className='status';st.textContent=T.okml;st.hidden=false}
   else{ev('form_whatsapp');var u='https://wa.me/'+WA+'?text='+encodeURIComponent(m),w=window.open(u,'_blank');if(w){try{w.opener=null}catch(x){}}
    if(!w){st.className='status bad';st.textContent=T.block+' ';var a=d.createElement('a');a.href=u;a.target='_blank';a.rel='noopener';a.textContent='wa.me/'+WA;st.appendChild(a)}else{st.className='status';st.textContent=T.okwa}st.hidden=false}
   btn.disabled=false;btn.removeAttribute('aria-busy');lbl.textContent=T.sendLbl},250)}
 f.addEventListener('submit',function(e){e.preventDefault();go(method()==='email'?'mail':'wa')});
 if(mail)mail.addEventListener('click',function(){go('mail')});
 /* industries page: a demo button fills category and note; a note the visitor wrote is never overwritten */
 var last='';d.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('[data-ind]');if(!a)return;var k=$('lf-k'),n=$('lf-d');
  if(k)k.selectedIndex=+a.getAttribute('data-cat')+1;if(n&&(!n.value.trim()||n.value===last)){n.value=last=a.getAttribute('data-ind')}});
}

/* header glass + reading progress; hero light follows the pointer (desktop, motion allowed) */
(function(){var hd=d.querySelector('.hd'),pg=hd&&hd.querySelector('.pg'),t=false;if(!hd)return;
function u(){t=false;var y=pageYOffset||0,m=h.scrollHeight-innerHeight;hd.classList.toggle('sc',y>8);if(pg)pg.style.transform='scaleX('+(m>0?Math.min(1,y/m):0).toFixed(4)+')'}
addEventListener('scroll',function(){if(!t){t=true;requestAnimationFrame(u)}},{passive:true});u();
var hero=d.querySelector('.hero');
if(hero&&matchMedia('(hover:hover) and (pointer:fine)').matches&&!matchMedia('(prefers-reduced-motion:reduce)').matches){var q=false,px=0,py=0;
 hero.addEventListener('pointermove',function(e){var r=hero.getBoundingClientRect();px=(e.clientX-r.left)/r.width-.5;py=(e.clientY-r.top)/r.height-.5;if(!q){q=true;requestAnimationFrame(function(){q=false;hero.style.setProperty('--lx',(px*-42).toFixed(1)+'px');hero.style.setProperty('--ly',(py*-30).toFixed(1)+'px')})}},{passive:true})}
})();

/* scroll-spy: mark the nav link of the section in view */
(function(){var links=[].slice.call(d.querySelectorAll('.nav a[href*="#"]'));if(!links.length||!('IntersectionObserver' in window))return;
var map={};links.forEach(function(a){var id=a.getAttribute('href').split('#')[1];var s=id&&d.getElementById(id);if(s&&a.pathname===location.pathname)map[id]=a});
var ids=Object.keys(map);if(!ids.length)return;
var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){links.forEach(function(a){a.removeAttribute('aria-current')});if(map[e.target.id])map[e.target.id].setAttribute('aria-current','true')}})},{rootMargin:'-45% 0px -50% 0px'});
[].forEach.call(d.querySelectorAll('section[id]'),function(x){io.observe(x)});   /* sections without a nav link (FAQ) clear the mark */
addEventListener('scroll',function(){if((pageYOffset||0)<200)links.forEach(function(a){a.removeAttribute('aria-current')})},{passive:true})})();
/* dock + tilt (mouse only, motion allowed): nav links swell by distance from the cursor; project previews tilt toward it */
if(matchMedia('(hover:hover) and (pointer:fine)').matches&&!matchMedia('(prefers-reduced-motion:reduce)').matches){
 var nv=d.querySelector('.nav'),na=nv?[].slice.call(nv.querySelectorAll('a')):[];
 if(nv){nv.addEventListener('pointermove',function(e){na.forEach(function(a){var r=a.getBoundingClientRect(),k=Math.max(0,1-Math.abs(e.clientX-r.left-r.width/2)/140);a.style.setProperty('--dk',(1+.2*k*k).toFixed(3))})},{passive:true});
  nv.addEventListener('pointerleave',function(){na.forEach(function(a){a.style.removeProperty('--dk')})})}
 [].forEach.call(d.querySelectorAll('.work .pv'),function(p){
  p.addEventListener('pointermove',function(e){var r=p.getBoundingClientRect(),x=(e.clientX-r.left)/r.width-.5,y=(e.clientY-r.top)/r.height-.5;
   p.classList.add('tilt');p.style.setProperty('--tx',x.toFixed(3));p.style.setProperty('--ty',(-y).toFixed(3));p.style.setProperty('--ta',(Math.hypot(x,y)*8.5).toFixed(2)+'deg')},{passive:true});   /* corner = 6deg */
  p.addEventListener('pointerleave',function(){p.classList.remove('tilt');p.style.setProperty('--ta','0deg')})})
 /* the same dock on every other button: each swells by its distance to the cursor (eased per frame), at most ~16px wider so wide buttons stay put */
 var bs=[].slice.call(d.querySelectorAll('.btn,button,[role=tab],.lang')).filter(function(b){return !b.closest('.nav,.nq,.sheet')}),cx=-1e4,cy=-1e4,run=false;
 bs.forEach(function(b){b.dk=1});
 function dock(){run=false;bs.forEach(function(b){var r=b.getBoundingClientRect(),t=1;
  if(r.width&&r.bottom>0&&r.top<innerHeight){var dx=Math.max(r.left-cx,0,cx-r.right),dy=Math.max(r.top-cy,0,cy-r.bottom),k=Math.max(0,1-Math.hypot(dx,dy)/110);t=1+k*k*Math.min(.15,16/r.width)}
  var n=b.dk+(t-b.dk)*.22;if(Math.abs(t-n)<.0005)n=t;if(n!==b.dk){b.dk=n;b.style.setProperty('--dk',n.toFixed(4))}if(n!==t)run=true});
  if(run)requestAnimationFrame(dock)}
 function kick(){if(!run){run=true;requestAnimationFrame(dock)}}
 addEventListener('pointermove',function(e){cx=e.clientX;cy=e.clientY;kick()},{passive:true});
 addEventListener('scroll',kick,{passive:true});
 d.documentElement.addEventListener('pointerleave',function(){cx=cy=-1e4;kick()})}
/* FAQ group filter (without JS every group shows) */
var fb=[].slice.call(d.querySelectorAll('.fq-tabs button')),fc=[].slice.call(d.querySelectorAll('.fcat'));
fb.forEach(function(b){b.addEventListener('click',function(){var c=b.getAttribute('data-cat');fb.forEach(function(x){x.setAttribute('aria-pressed',x===b)});fc.forEach(function(g){g.hidden=c!=='all'&&g.getAttribute('data-cat')!==c})})});
var y=d.getElementById('yr');if(y)y.textContent=new Date().getFullYear();
})();
