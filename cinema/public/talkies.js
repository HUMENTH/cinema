(()=>{const root=document.getElementById('cine'),bar=root&&root.querySelector('.bar');if(!bar)return;
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';'),hi=()=>(localStorage.L||'hi')=='hi',T=f=>hi()?f.title_hi||f.title:f.title;
const api=async m=>{const[n,a]=[].concat(m);const r=await fetch('/api/method/cinema.talkies.'+n,{method:'POST',headers:{'Content-Type':'application/json','X-Frappe-CSRF-Token':CSRF},body:JSON.stringify(a||{})});return(await r.json()).message};
if(!sessionStorage.curtain){sessionStorage.curtain=1;document.body.insertAdjacentHTML('beforeend','<div class="curtain"><i></i><i></i></div>');setTimeout(()=>document.querySelector('.curtain').remove(),1900)}
bar.insertAdjacentHTML('afterend','<div class="shows"><button data-s="time">⏳ टाइम मशीन</button><button data-s="album">🎟 टिकट एल्बम</button><button data-s="quiz">🧩 आज की पहेली</button></div>');
document.body.insertAdjacentHTML('beforeend','<dialog id="stage"></dialog>');const stage=document.getElementById('stage');
const show=(title,html)=>{stage.innerHTML='<button class="x">✕</button><h2>'+title+'</h2>'+html;if(!stage.open)stage.showModal()};
const card=f=>'<button class="reel'+(f.seen?' lit':'')+'" data-id="'+esc(f.name)+'"><img loading="lazy" alt="" src="'+esc(tm(f.poster))+'"><b>'+esc(T(f))+'</b></button>';
async function year(y){const r=await api(['year_films',{year:y}]);stage.querySelector('#yr').textContent=y;stage.querySelector('#yf').innerHTML=r.map(card).join('')||'—'}
async function time(){const r=await api('timeline'),max=Math.max(...r.map(x=>x[1])),seen=r.reduce((a,x)=>a+x[2],0);
show('⏳ सिनेमा की टाइम मशीन','<p>'+r[0][0]+' से '+r[r.length-1][0]+' · आपने '+seen+' फिल्में देखीं। किसी भी साल पर टैप कीजिए।</p><div class="years">'+r.map(([y,n,s])=>'<button data-y="'+y+'" title="'+y+': '+n+'" class="'+(s?'lit':'')+'" style="--h:'+Math.max(6,Math.sqrt(n/max)*100)+'%"><span>'+(y%10?'':y)+'</span></button>').join('')+'</div><h3 id="yr"></h3><div class="reels" id="yf"></div>');
stage.querySelector('.years').scrollLeft=1e6;year(r[r.length-1][0])}
function png(t){const c=document.createElement('canvas');c.width=900;c.height=360;const g=c.getContext('2d'),f=(s,x,y,size,col)=>{g.font=size+'px "Rozha One",serif';g.fillStyle=col;g.fillText(s,x,y,600)};
g.fillStyle='#fff1d6';g.fillRect(0,0,900,360);g.strokeStyle='#8a1c2c';g.lineWidth=8;g.strokeRect(18,18,864,324);g.setLineDash([10,10]);g.beginPath();g.moveTo(680,18);g.lineTo(680,342);g.stroke();
f('शिवम टॉकीज',50,80,40,'#8a1c2c');f(T(t),50,185,58,'#1d0a0f');f((t.year||'')+'  ·  '+(t.watched_on||'तारीख याद नहीं'),50,260,30,'#5a3a3f');f('बालकनी',720,110,44,'#8a1c2c');f('₹ यादें',720,200,34,'#1d0a0f');f('#'+t.ticket.slice(-5),720,280,26,'#5a3a3f');
const a=document.createElement('a');a.href=c.toDataURL();a.download='ticket.png';a.click()}
let mine=[];async function album(){mine=await api('tickets');show('🎟 टिकट एल्बम · '+mine.length,mine.length?'<div class="tickets">'+mine.map((t,i)=>'<div class="ticket"><img alt="" src="'+esc(tm(t.poster))+'"><div data-id="'+esc(t.name)+'"><b>'+esc(T(t))+'</b><small>'+(t.watched_on||'—')+'</small></div><button data-p="'+i+'">⬇</button></div>').join('')+'</div>':'<p>पहली फिल्म दर्ज कीजिए, पहला टिकट यहाँ छपेगा।</p>')}
let Q,blur;async function quiz(){Q=await api('puzzle');blur=28;show('🧩 पहचानो कौन‍सी फिल्म?','<div class="puzzle"><div><img id="pz" alt="" style="filter:blur(28px)" src="'+esc(tm(Q.poster))+'"></div><p>'+Q.options.map(o=>'<button data-o="'+esc(o.name)+'">'+esc(T(o))+'</button>').join('')+'</p><h3 id="msg">गलत जवाब पर पोस्टर थोड़ा साफ़ होगा</h3></div>')}
root.querySelector('.shows').onclick=e=>{const s=e.target.dataset.s;if(s)({time,album,quiz})[s]()};
stage.onclick=e=>{const b=e.target.closest('button,[data-id]');if(!b)return;const d=b.dataset;if(b.className=='x')return stage.close();if(d.y)return year(+d.y);if(d.p)return png(mine[d.p]);
if(d.o){const img=stage.querySelector('#pz'),won=d.o==Q.answer;blur=won?0:Math.max(4,blur-8);img.style.filter='blur('+blur+'px)';b.classList.add(won?'right':'wrong');stage.querySelector('#msg').textContent=won?'🎉 शाबाश! सही पहचाना।':'फिर कोशिश कीजिए';return}
if(d.id){stage.close();cineOpen(d.id)}}})();
