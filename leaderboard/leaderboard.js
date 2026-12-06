(function(){
  'use strict';
  var PAGE = 50;
  var DATA_URL = {wipe:'../data/this-wipe.json', all:'../data/all-time.json'};
  var cache = {};
  var state = {period:'wipe', cat:null, q:'', limit:PAGE, me:null};
  var el = function(id){return document.getElementById(id);};

  function h(tag, cls, text){var e=document.createElement(tag); if(cls) e.className=cls; if(text!=null) e.textContent=text; return e;}
  function fmt(n, key){
    if(key==='KD') return Number(n).toFixed(2);
    return Number(n||0).toLocaleString('en-US');
  }
  function avatar(p, size){
    var a = h('span','avatar');
    var letter = (p.name||'?').trim().charAt(0).toUpperCase() || '?';
    if(p.avatar){
      var img = new Image(); img.alt=''; img.loading='lazy'; img.referrerPolicy='no-referrer';
      img.onerror=function(){a.textContent=letter;};
      img.src=p.avatar; a.appendChild(img);
    } else { a.textContent=letter; }
    return a;
  }
  function profileUrl(p){return 'https://steamcommunity.com/profiles/'+p.id;}

  function load(period){
    if(cache[period]) return Promise.resolve(cache[period]);
    var bust = Math.floor(Date.now()/60000);
    return fetch(DATA_URL[period]+'?v='+bust, {cache:'no-cache'}).then(function(r){
      if(!r.ok) throw new Error(r.status); return r.json();
    }).then(function(d){cache[period]=d; return d;});
  }

  function catHasAnyStat(d, c){
    return d.players.some(function(p){
      if((p.score[c.id]||0)>0) return true;
      return (c.columns||[]).some(function(col){
        return col[0]!=='KD' && (p.s[col[0]]||0)>0;
      });
    });
  }
  function visibleCats(d){
    // Hide a tab only when nobody has any stat in that category.
    return d.categories.filter(function(c){ return catHasAnyStat(d, c); });
  }
  function ranked(d, catId){
    // Every tracked player, including 0-score, so the table under the podium is full.
    return d.players.slice().sort(function(a,b){
      return (b.score[catId]-a.score[catId])
        || ((b.s.PVPKills||0)-(a.s.PVPKills||0))
        || ((b.s.KD||0)-(a.s.KD||0))
        || ((a.s.Deaths||0)-(b.s.Deaths||0))
        || a.name.localeCompare(b.name);
    });
  }

  function relTime(iso){
    var t = Date.parse(iso); if(isNaN(t)) return '';
    var m = Math.max(0, Math.round((Date.now()-t)/60000));
    if(m<1) return 'just now';
    if(m<60) return m+' min ago';
    var hrs = Math.round(m/60); if(hrs<48) return hrs+' h ago';
    return Math.round(hrs/24)+' days ago';
  }
  function showUpdated(d){
    var u = el('updated');
    if(!d || !d.updated){u.textContent='Waiting for the first data sync'; u.className='updated'; return;}
    var t = new Date(d.updated);
    var abs = t.toLocaleString('en-US',{timeZone:'America/Los_Angeles',month:'short',day:'numeric',hour:'numeric',minute:'2-digit'});
    u.textContent = 'Last updated '+abs+' PT ('+relTime(d.updated)+')';
    u.className = 'updated'+((Date.now()-t.getTime())>3*3600*1000?' stale':'');
  }

  function renderTabs(d, cats){
    var box = el('catTabs'); box.textContent='';
    cats.forEach(function(c){
      var b = h('button','tab'+(c.id===state.cat?' on':''), c.label); b.type='button'; b.setAttribute('role','tab');
      b.onclick=function(){state.cat=c.id; state.limit=PAGE; render();};
      box.appendChild(b);
    });
    box.hidden = cats.length<2;
  }

  function podiumCard(p, rank, cat){
    var c = h('div','pod r'+rank+(p.id===state.me?' me':''));
    c.appendChild(h('div','medal','#'+rank));
    var a = avatar(p); c.appendChild(a);
    var n = h('a','pname',p.name); n.href=profileUrl(p); n.target='_blank'; n.rel='noopener'; c.appendChild(n);
    var sc = h('div','pscore', fmt(p.score[cat.id])); sc.appendChild(h('small',null,'SCORE')); c.appendChild(sc);
    var st = h('div','pstats');
    cat.columns.slice(0,4).forEach(function(col){
      var d = h('div'); d.appendChild(h('b',null,fmt(p.s[col[0]],col[0]))); d.appendChild(h('span',null,col[1])); st.appendChild(d);
    });
    c.appendChild(st);
    return c;
  }


  // ---- Signed in with Steam: "My stats" card ----
  function renderMine(d, cat, rows){
    var box = el('mine'); if(!box) return;
    box.textContent = '';
    if(!state.me){ box.hidden = true; return; }
    box.hidden = false;
    var idx = -1;
    for(var i=0;i<rows.length;i++){ if(rows[i].id===state.me){ idx=i; break; } }
    var who = window.TetanusAuth && window.TetanusAuth.user;
    var head = h('div','mine-head');
    var title = h('div','mine-title');
    title.appendChild(h('b',null,'Your stats'));
    title.appendChild(h('span',null,(state.period==='all'?'All time':'This wipe')+' \u00b7 '+cat.label));
    head.appendChild(title);
    if(idx<0){
      box.appendChild(head);
      box.appendChild(h('p','mine-none',
        (who && who.name ? who.name+', you' : 'You')+" aren't on the board yet. Play on the server and your stats show up about 15 minutes later. "+
        "Admins and players who opted out (/pr optout) are not listed."));
      return;
    }
    var p = rows[idx];
    var who2 = h('div','mine-who'); who2.appendChild(avatar(p)); who2.appendChild(h('span','n',p.name));
    head.insertBefore(who2, title);
    var jump = h('button','btn ghost mine-jump','Jump to me'); jump.type='button'; jump.onclick=jumpToMe; head.appendChild(jump);
    box.appendChild(head);
    var grid = h('div','mine-grid');
    var cells = [['Rank','#'+(idx+1)+' of '+rows.length],['Score',fmt(p.score[cat.id])]];
    cat.columns.forEach(function(col){ cells.push([col[1], fmt(p.s[col[0]],col[0])]); });
    cells.forEach(function(c){ var g = h('div'); g.appendChild(h('b',null,c[1])); g.appendChild(h('span',null,c[0])); grid.appendChild(g); });
    box.appendChild(grid);
  }
  function jumpToMe(){
    var d = cache[state.period]; if(!d) return;
    var cat = visibleCats(d).filter(function(c){return c.id===state.cat;})[0]; if(!cat) return;
    var rows = ranked(d, cat.id);
    var idx = -1; for(var i=0;i<rows.length;i++){ if(rows[i].id===state.me){ idx=i; break; } }
    if(idx<0) return;
    state.q=''; el('q').value='';
    if(idx>=3 && state.limit < idx-2) state.limit = idx-2;
    render();
    var target = document.querySelector('tr.me, .pod.me');
    if(target){
      target.scrollIntoView({block:'center', behavior:'smooth'});
      target.classList.add('flash'); setTimeout(function(){ target.classList.remove('flash'); }, 1800);
    }
  }

  function render(){
    var d = cache[state.period];
    showUpdated(d);
    var empty = el('empty'), pod = el('podium'), tw = el('tableWrap'), mw = el('moreWrap');
    pod.textContent=''; el('tbody').textContent=''; el('thead').textContent=''; tw.hidden=true; mw.hidden=true; empty.hidden=true;
    var cats = visibleCats(d);
    if(!cats.length){
      el('catTabs').textContent=''; if(el('mine')) el('mine').hidden=true;
      empty.hidden=false;
      empty.textContent = d.updated ? 'No stats recorded yet this wipe. Get out there and make some noise.' :
        'The leaderboard is warming up. Stats appear here after the first sync with the server.';
      return;
    }
    if(!cats.some(function(c){return c.id===state.cat;})) state.cat = cats[0].id;
    renderTabs(d, cats);
    var cat = cats.filter(function(c){return c.id===state.cat;})[0];
    var rows = ranked(d, cat.id);
    renderMine(d, cat, rows);
    var q = state.q.trim();

    if(!q){
      var order = [2,1,3];
      order.forEach(function(r){ if(rows[r-1]) pod.appendChild(podiumCard(rows[r-1], r, cat)); });
    }

    var list = rows.map(function(p,i){return {p:p, rank:i+1};});
    if(q){
      var m = q.match(/\d{17}/); var id = m ? m[0] : null; var ql = q.toLowerCase();
      list = list.filter(function(x){ return id ? x.p.id===id : (x.p.name.toLowerCase().indexOf(ql)>-1 || x.p.id.indexOf(q)===0); });
      if(!list.length){ empty.hidden=false; empty.textContent='No player found for "'+q+'" in '+cat.label+'.'; return; }
    } else {
      list = list.slice(3);
    }
    if(!list.length) return;

    var tr = h('tr'); tr.appendChild(h('th',null,'#')); tr.appendChild(h('th',null,'Player')); tr.appendChild(h('th',null,'Score'));
    cat.columns.forEach(function(c){tr.appendChild(h('th',null,c[1]));});
    el('thead').appendChild(tr);
    var shown = list.slice(0, state.limit);
    shown.forEach(function(x){
      var r = h('tr', (x.rank<=3?'top3':'')+(x.p.id===state.me?' me':''));
      r.appendChild(h('td',null,String(x.rank)));
      var td = h('td'); var a = h('a','pl'); a.href=profileUrl(x.p); a.target='_blank'; a.rel='noopener';
      a.appendChild(avatar(x.p)); a.appendChild(h('span','n',x.p.name)); td.appendChild(a); r.appendChild(td);
      r.appendChild(h('td','score',fmt(x.p.score[cat.id])));
      cat.columns.forEach(function(c){r.appendChild(h('td',null,fmt(x.p.s[c[0]],c[0])));});
      el('tbody').appendChild(r);
    });
    tw.hidden=false;
    mw.hidden = list.length<=state.limit;
    var f = el('formulas'); f.textContent='';
    d.categories.forEach(function(c){var li=h('li'); li.appendChild(h('b',null,c.label+': ')); li.appendChild(document.createTextNode(c.desc)); f.appendChild(li);});
  }

  function setPeriod(p){
    state.period=p; state.limit=PAGE;
    Array.prototype.forEach.call(document.querySelectorAll('#periodTabs .tab'),function(b){b.classList.toggle('on',b.dataset.period===p);});
    load(p).then(render).catch(function(){
      el('updated').textContent='Could not load stats right now. Try again in a minute.';
    });
  }

  document.querySelectorAll('#periodTabs .tab').forEach(function(b){b.onclick=function(){setPeriod(b.dataset.period);};});
  el('q').addEventListener('input', function(e){state.q=e.target.value; state.limit=PAGE; if(cache[state.period]) render();});
  el('more').onclick=function(){state.limit+=PAGE; render();};
  setInterval(function(){showUpdated(cache[state.period]);}, 30000);
  // Steam sign-in (assets/auth.js). Does nothing unless the feature flag is on.
  if(window.TetanusAuth && window.TetanusAuth.enabled){
    var setMe = function(u){ state.me = u ? u.steamid : null; if(cache[state.period]) render(); };
    window.TetanusAuth.onChange(setMe);
    window.TetanusAuth.ready.then(setMe);
  }
  // Fill the formula list even before the first render completes.
  load('wipe').then(function(d){
    var f = el('formulas'); d.categories.forEach(function(c){var li=h('li'); li.appendChild(h('b',null,c.label+': ')); li.appendChild(document.createTextNode(c.desc)); f.appendChild(li);});
    render();
  }).catch(function(){ el('updated').textContent='Could not load stats right now. Try again in a minute.'; });
})();
