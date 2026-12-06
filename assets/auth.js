/* TETANUS "Sign in through Steam" control.
 * Reads window.TETANUS_AUTH (assets/auth-config.js). When disabled this file does nothing at all.
 * Exposes window.TetanusAuth = {enabled, user, ready, onChange(fn), login(), logout()}.
 * We keep only SteamID64, display name and avatar URL (see /privacy/). */
(function(){
  'use strict';
  var cfg = window.TETANUS_AUTH || {};
  var api = String(cfg.api || '').replace(/\/+$/, '');
  var listeners = [];
  var scriptSrc = (document.currentScript && document.currentScript.src) || '';
  var auth = window.TetanusAuth = {
    enabled: false, user: null, ready: Promise.resolve(null),
    onChange: function(fn){ listeners.push(fn); },
    login: function(){}, logout: function(){}
  };
  if(!cfg.enabled || !/^https?:\/\//.test(api)) return;
  auth.enabled = true;

  var STORE = 'tetanus.steam.session';
  var BUTTON_IMG = 'https://community.fastly.steamstatic.com/public/images/signinthroughsteam/sits_01.png'; // official Valve button
  var root = null;

  function rel(path){ try { return new URL(path, scriptSrc).href; } catch(e){ return path; } }
  function loadStyle(){
    var l = document.createElement('link'); l.rel = 'stylesheet'; l.href = rel('auth.css'); document.head.appendChild(l);
  }
  function getToken(){
    try {
      var s = JSON.parse(localStorage.getItem(STORE) || 'null');
      if(s && s.token && s.exp * 1000 > Date.now()) return s.token;
      if(s) localStorage.removeItem(STORE);
    } catch(e){}
    return null;
  }
  function setToken(token, exp){ try { localStorage.setItem(STORE, JSON.stringify({token: token, exp: exp})); } catch(e){} }
  function clearToken(){ try { localStorage.removeItem(STORE); } catch(e){} }
  function notify(){ listeners.forEach(function(fn){ try { fn(auth.user); } catch(e){} }); }
  function h(tag, cls, text){ var e = document.createElement(tag); if(cls) e.className = cls; if(text != null) e.textContent = text; return e; }

  function toast(msg){
    var t = h('div', 'sa-toast', msg); t.setAttribute('role', 'status'); document.body.appendChild(t);
    setTimeout(function(){ if(t.parentNode) t.parentNode.removeChild(t); }, 6000);
  }
  var ERRORS = {
    cancelled: 'Steam sign-in was cancelled.',
    verification_failed: 'Steam sign-in could not be verified. Please try again.',
    steam_unavailable: 'Steam is not answering right now. Please try again in a minute.'
  };

  function loginUrl(){
    return api + '/login?return=' + encodeURIComponent(location.origin + location.pathname);
  }
  auth.login = function(){ location.href = loginUrl(); };

  function safeAvatar(u){
    try { var x = new URL(u); return x.protocol === 'https:' && /(^|\.)steamstatic\.com$|\.akamaihd\.net$/.test(x.hostname) ? x.href : null; } catch(e){ return null; }
  }

  function render(){
    if(!root) return;
    root.textContent = '';
    var u = auth.user;
    if(!u){
      var a = h('a', 'sa-btn'); a.href = loginUrl(); a.rel = 'nofollow'; a.title = 'Sign in through Steam';
      var img = new Image(); img.alt = 'Sign in through Steam'; img.width = 180; img.height = 35; img.referrerPolicy = 'no-referrer';
      img.onerror = function(){ a.textContent = 'Sign in through Steam'; a.className = 'sa-btn sa-text'; };
      img.src = BUTTON_IMG; a.appendChild(img); root.appendChild(a);
      return;
    }
    var btn = h('button', 'sa-me'); btn.type = 'button'; btn.setAttribute('aria-haspopup', 'true'); btn.setAttribute('aria-expanded', 'false');
    var av = h('span', 'sa-av'); var src = safeAvatar(u.avatar);
    if(src){ var im = new Image(); im.alt = ''; im.referrerPolicy = 'no-referrer'; im.onerror = function(){ av.textContent = (u.name || '?').charAt(0).toUpperCase(); }; im.src = src; av.appendChild(im); }
    else av.textContent = (u.name || '?').charAt(0).toUpperCase();
    btn.appendChild(av); btn.appendChild(h('span', 'sa-name', u.name));
    var menu = h('div', 'sa-menu'); menu.hidden = true;
    menu.appendChild(h('p', null, 'Signed in with Steam'));
    var prof = h('a', null, 'My Steam profile'); prof.href = 'https://steamcommunity.com/profiles/' + u.steamid; prof.target = '_blank'; prof.rel = 'noopener'; menu.appendChild(prof);
    var priv = h('a', null, 'Privacy'); priv.href = cfg.privacyUrl || rel('../privacy/'); menu.appendChild(priv);
    var out = h('button', null, 'Sign out'); out.type = 'button'; out.onclick = function(){ auth.logout(); }; menu.appendChild(out);
    btn.onclick = function(e){ e.stopPropagation(); menu.hidden = !menu.hidden; btn.setAttribute('aria-expanded', String(!menu.hidden)); };
    document.addEventListener('click', function(e){ if(!root.contains(e.target)){ menu.hidden = true; btn.setAttribute('aria-expanded', 'false'); } });
    document.addEventListener('keydown', function(e){ if(e.key === 'Escape'){ menu.hidden = true; btn.setAttribute('aria-expanded', 'false'); } });
    root.appendChild(btn); root.appendChild(menu);
  }

  function setUser(u){
    var changed = (auth.user && auth.user.steamid) !== (u && u.steamid);
    auth.user = u; render(); if(changed) notify();
  }

  auth.logout = function(){
    var token = getToken();
    clearToken();
    setUser(null);
    return fetch(api + '/logout', { method: 'POST', credentials: 'include', headers: token ? { Authorization: 'Bearer ' + token } : {} }).catch(function(){});
  };

  function fetchMe(){
    var token = getToken();
    return fetch(api + '/me', { credentials: 'include', headers: token ? { Authorization: 'Bearer ' + token } : {} })
      .then(function(r){
        if(r.status === 401){ clearToken(); return null; }
        if(!r.ok) return null;
        return r.json().then(function(j){ return j && j.user; });
      }).catch(function(){ return null; });
  }
  function exchange(code){
    return fetch(api + '/exchange', { method: 'POST', credentials: 'include', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ code: code }) })
      .then(function(r){ return r.ok ? r.json() : Promise.reject(new Error(String(r.status))); })
      .then(function(j){ setToken(j.token, j.expires); })
      .catch(function(){ toast(ERRORS.verification_failed); });
  }

  function mount(){
    loadStyle();
    root = h('div', 'sa'); root.id = 'steam-auth';
    var slot = document.querySelector('[data-steam-auth-slot]');
    if(slot) slot.appendChild(root);
    else { var strip = h('div', 'sa-strip'); strip.appendChild(root); document.body.insertBefore(strip, document.body.firstChild); }
    render();
  }

  function boot(){
    mount();
    // The Worker sends the player back with #steam_code=... (or #steam_login=ok / #steam_error=...). Read it, then scrub the URL.
    var params = new URLSearchParams(location.hash.replace(/^#/, ''));
    var code = params.get('steam_code'), err = params.get('steam_error');
    if(location.hash.indexOf('steam_') > -1){ try { history.replaceState(null, '', location.pathname + location.search); } catch(e){} }
    var p = Promise.resolve();
    if(code) p = exchange(code);
    else if(err) toast(ERRORS[err] || ERRORS.verification_failed);
    auth.ready = p.then(fetchMe).then(function(u){ setUser(u || null); return auth.user; });
  }
  if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot); else boot();
})();
