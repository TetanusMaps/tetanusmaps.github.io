(function(){
'use strict';
var DATA_URL = new URLSearchParams(location.search).get('data') || '../data/board.json';
var $ = function(id){return document.getElementById(id);};
var state = {when:'wipe', cat:'pvp_kills', who:'all', names:true};
var board = null;

function icon(id){ var svg=(window.LB_ICONS||{})[id]; if(!svg) return null; var e=h('span','ico'); e.innerHTML=svg; return e; }
  function h(tag, cls, text){var e=document.createElement(tag); if(cls) e.className=cls; if(text!=null) e.textContent=text; return e;}
function fmt(v, f){
  if(f==='f2') return Number(v).toFixed(2);
  if(f==='pct') return Number(v).toFixed(1)+'%';
  if(f==='m') return Number(v).toLocaleString('en-US',{maximumFractionDigits:1})+' m';
  return Number(v).toLocaleString('en-US');
}
function readHash(){
  var p = new URLSearchParams(location.hash.slice(1));
  if(p.get('when')) state.when=p.get('when'); if(p.get('cat')) state.cat=p.get('cat');
  if(p.get('who')) state.who=p.get('who'); if(p.get('names')==='0') state.names=false;
}
function writeHash(){
  var p = new URLSearchParams({when:state.when,cat:state.cat,who:state.who,names:state.names?'1':'0'});
  history.replaceState(null,'','#'+p.toString());
}
var SILHOUETTE = '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="8" r="4.2"/><path d="M3.5 21c.6-4.6 4.2-7 8.5-7s7.9 2.4 8.5 7z"/></svg>';

function avatar(row, showName){
  var a = h('span','avatar'+((row.named&&showName)?'':' anon'));
  if(row.named && showName){
    if(row.avatar){ var img=new Image(); img.alt=''; img.referrerPolicy='no-referrer'; img.src=row.avatar; a.appendChild(img); }
    else a.textContent = row.name.charAt(0).toUpperCase();
  } else a.innerHTML = SILHOUETTE;
  return a;
}
function relTime(iso){
  var m = Math.max(0, Math.round((Date.now()-Date.parse(iso))/60000));
  if(m<1) return 'just now'; if(m<60) return m+' min ago';
  var hrs=Math.round(m/60); return hrs<48 ? hrs+' h ago' : Math.round(hrs/24)+' days ago';
}
function showUpdated(){
  var t = new Date(board.updated);
  var abs = t.toLocaleString('en-US',{timeZone:'America/Los_Angeles',month:'short',day:'numeric',hour:'numeric',minute:'2-digit'});
  $('updated').textContent = 'Updated '+abs+' PT';
  $('wipeLabel').textContent = board.wipe_label;
}

function renderControls(){
  var w = $('when'); w.textContent='';
  board.whens.forEach(function(x){
    var b=h('button',x.id===state.when?'on':'',x.label); b.type='button';
    b.onclick=function(){state.when=x.id; render();}; w.appendChild(b);
  });
  Array.prototype.forEach.call(document.querySelectorAll('#who button'),function(b){
    b.classList.toggle('on', b.dataset.v===state.who);
    b.onclick=function(){state.who=b.dataset.v; render();};
  });
  $('showNames').checked = state.names;
  $('swt').textContent = state.names ? 'Show opted-in names' : 'Names hidden (everyone anonymous)';
  var cats=$('cats'); cats.textContent='';
  var groups=[]; board.categories.forEach(function(c){ if(groups.indexOf(c.group)<0) groups.push(c.group); });
  groups.forEach(function(g){
    var box=h('div','grp'+(g==='Funny'?' funny':'')); box.appendChild(h('span',null,g)); var inner=h('div');
    board.categories.filter(function(c){return c.group===g;}).forEach(function(c){
      var b=h('button','tab'+(c.id===state.cat?' on':'')); b.type='button'; b.setAttribute('role','tab');
      var ic=icon(c.id); if(ic) b.appendChild(ic);
      b.appendChild(h('span',null,c.label));
      b.onclick=function(){state.cat=c.id; render();}; inner.appendChild(b);
    });
    box.appendChild(inner); cats.appendChild(box);
  });
}

function render(){
  var cat = board.categories.filter(function(c){return c.id===state.cat;})[0] || board.categories[0]; state.cat=cat.id;
  var when = board.whens.filter(function(x){return x.id===state.when;})[0] || board.whens[0]; state.when=when.id;
  writeHash(); renderControls();
  var t=$('catTitle'); t.textContent=''; var ti=icon(cat.id); if(ti) t.appendChild(ti); t.appendChild(h('span',null,cat.label));
  $('catDesc').textContent = cat.desc || '';
  var rows = (when.boards[cat.id]||[]);
  // "Named only" filters the shown top 10 down to opted-in players (re-ranked list keeps original rank numbers).
  var list = rows.filter(function(r){ return state.who==='all' || (r.named && state.names); });
  var ol=$('rows'); ol.textContent=''; var empty=$('empty'); empty.hidden=true;
  $('topBadge').textContent = state.who==='named' ? 'NAMED PLAYERS IN TOP 10' : 'TOP 10';
  if(!list.length){
    empty.hidden=false;
    empty.textContent = rows.length ? (!state.names && state.who==='named' ? 'Names are switched off, so there is nobody to show here.' : 'Nobody in the top 10 here has opted in to showing their name yet.')
      : 'Nobody has a score in this category yet.';
    return;
  }
  var max = Math.max.apply(null, rows.map(function(r){return r.value;}));
  list.forEach(function(r){
    var li=h('li','row r'+r.rank);
    var fill=h('span','bar-fill'); fill.style.width=Math.max(6, Math.round(100*r.value/max))+'%'; li.appendChild(fill);
    li.appendChild(h('span','rank',String(r.rank)));
    li.appendChild(avatar(r, state.names));
    var who=h('span','who'); var shownNamed = r.named && state.names;
    var nm = shownNamed ? h('a','name',r.name) : h('span','name anon', r.alias);
    if(shownNamed){ nm.href='https://steamcommunity.com/profiles/'+r.id; nm.target='_blank'; nm.rel='noopener'; }
    who.appendChild(nm);
    if(r.detail) who.appendChild(h('span','detail',r.detail));
    li.appendChild(who);
    var val=h('span','val'); val.appendChild(h('b',null,fmt(r.value,cat.fmt))); if(cat.fmt==='int') val.appendChild(h('small',null,cat.unit)); li.appendChild(val);
    ol.appendChild(li);
  });
}

fetch(DATA_URL,{cache:'no-cache'}).then(function(r){return r.json();}).then(function(d){
  board=d; readHash(); $('ribbon').hidden=!d.example; showUpdated(); render();
}).catch(function(){ $('updated').textContent='Could not load stats right now.'; });

$('showNames').addEventListener('change',function(e){state.names=e.target.checked; if(!state.names && state.who==='named') state.who='all'; render();});
})();
