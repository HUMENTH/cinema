(()=>{
const $=s=>document.querySelector(s),esc=s=>String(s??'').replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';');
let L=localStorage.L||'hi',V='home',page=0,cur,people=[],timer;
const W={hi:{home:'होम',all:'सभी फ़िल्में',diary:'डायरी',watchlist:'देखनी है',suggested:'आपके लिए सुझाई',new:'नई रिलीज़',top:'ऊँची रेटिंग',holly:'हॉलीवुड',mark:'देखी दर्ज करें',list:'देखनी है सूची में',unlist:'सूची से हटाएँ',send:'सुझाएँ',rate:'रेटिंग दें',more:'और दिखाएँ',views:'कुल बार',this_year:'इस साल',hours:'घंटे',q:'खोजें',o:['सभी','भारतीय','हॉलीवुड'],s:['सभी','देखी','नहीं देखी']},
en:{home:'Home',all:'All films',diary:'Diary',watchlist:'Watchlist',suggested:'Suggested for you',new:'New releases',top:'Top rated',holly:'Hollywood',mark:'Mark watched',list:'Add to watchlist',unlist:'Remove from watchlist',send:'Suggest',rate:'Rate',more:'Load more',views:'Viewings',this_year:'This year',hours:'Hours',q:'Search',o:['All','Indian','Hollywood'],s:['All','Watched','Not watched']}};
async function api(m,a){const r=await fetch('/api/method/cinema.api.'+m,{method:'POST',headers:{'Content-Type':'application/json','X-Frappe-CSRF-Token':CSRF},body:JSON.stringify(a||{})});const j=await r.json();if(!r.ok){alert(j.exception||r.status);throw j}return j.message}
const T=f=>L=='hi'?f.title_hi||f.title:f.title,who=u=>(people.find(p=>p.name==u)||{}).first_name||u;
const card=f=>'<button class="fc" data-id="'+esc(f.name)+'">'+(f.poster?'<img loading="lazy" alt="" src="'+esc(tm(f.poster))+'">':'<span class="ph">'+esc(T(f))+'</span>')+'<b>'+esc(T(f))+'</b><br><small>'+(f.year||'')+(f.date?' · '+f.date:'')+'</small></button>';
function labels(){const w=W[L];document.documentElement.lang=L;document.querySelectorAll('[data-v]').forEach(b=>{b.textContent=w[b.dataset.v];b.className=b.dataset.v==V?'on':''});$('#q').placeholder=w.q;$('#tog').textContent=L=='hi'?'English':'हिन्दी';
for(const [id,k,vals] of [['#origin','o',['','IN','US']],['#seen','s',['','1','0']]]){const v=$(id).value;$(id).innerHTML=w[k].map((x,i)=>'<option value="'+vals[i]+'">'+x+'</option>').join('');$(id).value=v}}
async function show(add){labels();const w=W[L],v=V,box=$('#view');$('#filters').hidden=v!='all';
if(v=='home'){const r=await api('home');box.innerHTML=Object.entries(r).filter(x=>x[1].length).map(([k,a])=>'<h3>'+w[k]+'</h3><div class="rl">'+a.map(card).join('')+'</div>').join('')}
else if(v=='all'){page=add?page+1:0;const a={page};for(const k of['q','origin','seen','year','lang'])a[k]=$('#'+k).value;const r=await api('films',a);if(!add)box.innerHTML='<div class="gr"></div><button id="more">'+w.more+'</button>';box.querySelector('.gr').insertAdjacentHTML('beforeend',r.map(card).join(''));$('#more').hidden=r.length<36}
else{const u=box.dataset.u||ME,r=await api('diary',{user:u});box.innerHTML='<div class="ln">'+people.map(p=>'<button data-u="'+esc(p.name)+'" class="'+(p.name==u?'on':'')+'">'+esc(p.first_name)+'</button>').join('')+'</div><h3>'+['views','this_year','hours'].map(k=>w[k]+': '+r[k]).join(' · ')+'</h3><div class="gr">'+r.items.map(card).join('')+'</div>'}}
async function open_(id){const f=cur=await api('film',{name:id}),w=W[L],ext=(u,n)=>'<a target="_blank" rel="noopener" href="'+u+'">'+n+' ↗</a>';
$('#det').innerHTML='<button class="x" data-a="close">✕</button><h2>'+esc(T(f))+' <small>'+(f.year||'')+'</small></h2><p>'+[f.rating&&'★ '+f.rating.toFixed(1),f.genres,f.runtime&&f.runtime+' min',f.certificate,f.languages,f.director,f.budget&&'$'+f.budget.toLocaleString(),f.revenue&&'$'+f.revenue.toLocaleString()].filter(Boolean).map(esc).join(' · ')+'</p><p>'+esc(L=='hi'?f.overview_hi||f.overview:f.overview)+'</p><p class="ln">'+'<a href="/cinema/film/'+encodeURIComponent(f.name)+'">🔗</a>'+(f.tmdb_id?ext('https://www.themoviedb.org/movie/'+f.tmdb_id,'TMDB'):'')+(f.name[0]=='Q'?ext('https://www.wikidata.org/wiki/'+f.name,'Wikidata'):f.tmdb_id?ext('https://www.wikidata.org/w/index.php?search=haswbstatement%3AP4947%3D'+f.tmdb_id,'Wikidata'):'')+(f.trailer?ext('https://youtu.be/'+encodeURIComponent(f.trailer),'▶'):'')+'</p>'+
'<div class="ln"><input type="date" id="when" value="'+new Date().toLocaleDateString('en-CA')+'"><button class="on" data-a="log">✓ '+w.mark+'</button><button data-a="list">'+(f.listed?w.unlist:w.list)+'</button></div><p class="ln">'+f.logs.map(l=>'<span>'+esc(who(l.user))+' · '+(l.watched_on||'—')+(l.user==ME?' <button data-a="unlog" data-n="'+l.name+'">✕</button>':'')+'</span>').join('')+'</p>'+
'<div class="ln">'+w.rate+[1,2,3,4,5].map(n=>'<button data-a="star" data-n="'+n+'">'+n+'★</button>').join('')+'</div>'+f.reviews.map(r=>'<p>'+esc(who(r.user))+': '+'★'.repeat(r.stars)+' '+esc(r.review)+'</p>').join('')+
'<div class="ln"><select id="to">'+people.filter(p=>p.name!=ME).map(p=>'<option value="'+esc(p.name)+'">'+esc(p.first_name)+'</option>').join('')+'</select><button data-a="send">'+w.send+'</button></div><div class="cast">'+f.cast.map(c=>'<button data-a="fix" data-en="'+esc(c[1])+'">'+(c[4]?'<img loading="lazy" alt="" src="'+esc(tm('https://image.tmdb.org/t/p/w185'+c[4]))+'">':'')+esc(L=='hi'?c[2]||c[1]:c[1])+'</button>').join('')+'</div>';if(!$('#det').open)$('#det').showModal()}
$('#det').onclick=async e=>{const b=e.target.closest('button');if(!b)return;const a=b.dataset.a,film=cur.name;if(a=='close'){$('#det').close();return show()}
if(a=='log')await api('log',{film,date:$('#when').value});if(a=='unlog')await api('unlog',{name:b.dataset.n});if(a=='list')await api('toggle_list',{film});
if(a=='star'){const text=prompt('Review',(cur.reviews.find(r=>r.user==ME)||{}).review||'');if(text===null)return;await api('review',{film,stars:+b.dataset.n,text})}
if(a=='send'){await api('suggest',{film,to_user:$('#to').value});return alert('✓')}
if(a=='fix'){const hi=prompt(b.dataset.en,b.textContent);if(!hi)return;await api('fix_name',{en:b.dataset.en,hi});const c=cur.cast.find(c=>c[1]==b.dataset.en);if(c)b.lastChild.textContent=hi;return}
open_(film)};
$('#view').onclick=e=>{const b=e.target.closest('button');if(!b)return;if(b.id=='more')return show(true);if(b.dataset.u){$('#view').dataset.u=b.dataset.u;return show()}if(b.dataset.id)open_(b.dataset.id)};
document.querySelectorAll('[data-v]').forEach(b=>b.onclick=()=>{V=b.dataset.v;show()});
for(const k of['q','origin','seen','year','lang'])$('#'+k).oninput=()=>{clearTimeout(timer);timer=setTimeout(()=>{V='all';show()},350)};
$('#tog').onclick=()=>{L=localStorage.L=L=='hi'?'en':'hi';show()};
addEventListener('keydown',e=>{if(!['ArrowUp','ArrowDown'].includes(e.key))return;const a=[...($('#det').open?$('#det'):$('#cine')).querySelectorAll('button,a,input,select')].filter(x=>x.getClientRects().length);const n=a[a.indexOf(document.activeElement)+(e.key=='ArrowDown'?1:-1)];if(n){e.preventDefault();n.focus()}});
const X={hi:{q:'⚡ झटपट टिक',t:'🎲 आज क्या देखें',go:'सुझाओ',who:'कौन देखेगा',max:'अधिकतम मिनट',lang:'भाषा (Hindi…)',none:'कुछ नहीं मिला',with:'साथ में:',ok:'मैंने भी देखी',edit:'फिल्म सुधारें',del:'हटाएँ',top:'इस साल के पसंदीदा कलाकार'},en:{q:'⚡ Quick mark',t:'🎲 Tonight',go:'Suggest',who:'Who is watching',max:'Max minutes',lang:'Language',none:'Nothing found',with:'Watched with:',ok:'I watched it too',edit:'Edit film',del:'Delete',top:'Top actors this year'}};
let quick=false,seen=new Set();
$('#cine .bar').insertAdjacentHTML('beforeend','<button id="qm"></button><button id="tn"></button>');
const mark=()=>document.querySelectorAll('#view .fc').forEach(c=>c.classList.toggle('done',seen.has(c.dataset.id)));
const picks=c=>[...document.querySelectorAll(c+':checked')].map(i=>i.value).join(',');
const boxes=(cls,list)=>list.map(p=>'<label><input type="checkbox" class="'+cls+'" value="'+esc(p.name)+'"> '+esc(p.first_name)+'</label>').join('');
const show0=show;show=async add=>{$('#qm').textContent=X[L].q;$('#tn').textContent=X[L].t;await show0(add);seen=new Set(await api('my_seen'));mark();
if(V=='diary'){const r=await api('year_report',{user:$('#view').dataset.u||ME});$('#view').insertAdjacentHTML('beforeend','<h3>'+r.year+': '+r.count+' · '+r.hours+'h</h3><p>'+X[L].top+': '+r.actors.map(a=>esc(a[0])+' ('+a[1]+')').join(', ')+'</p><p>'+r.languages.map(a=>esc(a[0])+' '+a[1]).join(' · ')+'</p>')}};
$('#qm').onclick=()=>{quick=!quick;$('#qm').classList.toggle('on',quick);if(quick&&V!='all'){V='all';show()}};
const view0=$('#view').onclick;
$('#view').onclick=async e=>{const b=e.target.closest('.fc');if(!quick||!b)return view0(e);(await api('quick',{film:b.dataset.id}))?seen.add(b.dataset.id):seen.delete(b.dataset.id);mark()};
const open0=open_;open_=async id=>{await open0(id);const f=cur,x=X[L];
const pend=f.logs.find(l=>l.user!=ME&&(l.companions||'').split(',').includes(ME)&&!f.logs.some(m=>m.user==ME&&m.watched_on==l.watched_on));
$('#when').parentNode.insertAdjacentHTML('afterend','<p class="ln">'+x.with+boxes('cm',people.filter(p=>p.name!=ME))+(pend?'<button data-a="ok" data-d="'+(pend.watched_on||'')+'">'+esc(who(pend.user))+': '+x.ok+'</button>':'')+'<button data-a="fix" data-en="'+esc(f.title)+'">✎</button>'+(f.name.startsWith('m:')?'<button data-a="edit">'+x.edit+'</button><button data-a="del">'+x.del+'</button>':'')+'</p>')};
$('#tn').onclick=()=>{const x=X[L];$('#det').innerHTML='<button class="x" data-a="close">✕</button><h2>'+x.t+'</h2><p class="ln">'+x.who+': '+boxes('tu',people)+'</p><p class="ln"><input id="tl" placeholder="'+x.lang+'"><input id="tm" type="number" placeholder="'+x.max+'"><button class="on" data-a="go">'+x.go+'</button></p><div class="gr" id="tr"></div>';$('#det').showModal()};
const det0=$('#det').onclick;
$('#det').onclick=async e=>{const b=e.target.closest('button');if(!b)return;const a=b.dataset.a,x=X[L];
if(b.dataset.id)return open_(b.dataset.id);
if(a=='go'){const r=await api('tonight',{users:picks('.tu'),lang:$('#tl').value,minutes:+$('#tm').value||0});$('#tr').innerHTML=r.map(card).join('')||x.none;return}
if(a=='log'){await api('log',{film:cur.name,date:$('#when').value,companions:picks('.cm')});return open_(cur.name)}
if(a=='ok'){await api('log',{film:cur.name,date:b.dataset.d});return open_(cur.name)}
if(a=='fix'){const hi=prompt(b.dataset.en,b.dataset.en==cur.title?cur.title_hi:b.textContent);if(!hi)return;await api('fix_name',{en:b.dataset.en,hi,film:cur.name});return open_(cur.name)}
if(a=='edit'){const title=prompt('Title (English)',cur.title);if(!title)return;const title_hi=prompt('हिन्दी नाम',cur.title_hi)||'',year=+prompt('Year',cur.year)||0,poster=prompt('Poster link (https://)',cur.poster||'')||'';await api('edit_film',{name:cur.name,title,title_hi,year,poster});return open_(cur.name)}
if(a=='del'){if(!confirm(x.del+'?'))return;await api('delete_film',{name:cur.name});$('#det').close();return show()}
return det0(e)};
window.cineOpen=id=>open_(id);
api('members').then(p=>{people=p;show()});
})();
