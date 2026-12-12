/* TETANUS leaderboard category icons v2.
   Original vector illustrations drawn for TETANUS (hand-built SVG, 64x64, shared gradients). No third-party art,
   no game assets, no licensed sets: nothing to attribute. Animations live in leaderboard.css (a-* classes). */
(function(){
  var K = '#0f0907';
  var O = 'stroke="#0f0907" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"';
  var T = 'stroke="#0f0907" stroke-width="1.4" stroke-linejoin="round" stroke-linecap="round"';
  function V(b){ return '<svg viewBox="0 0 64 64" aria-hidden="true" focusable="false">' + b + '</svg>'; }
  function star(cx, cy, R, r, n, rot){
    var p = [], i, a, rad;
    for(i = 0; i < n * 2; i++){
      a = Math.PI * i / n + (rot || 0);
      rad = (i % 2) ? r : R * (0.86 + 0.22 * Math.abs(Math.sin(i * 1.7)));
      p.push((cx + rad * Math.cos(a)).toFixed(1) + ',' + (cy + rad * Math.sin(a)).toFixed(1));
    }
    return p.join(' ');
  }
  function lin(id, stops){
    return '<linearGradient id="' + id + '" x1="0" y1="0" x2="0" y2="1">' + stops.map(function(s){ return '<stop offset="' + s[0] + '" stop-color="' + s[1] + '"/>'; }).join('') + '</linearGradient>';
  }
  function rad(id, stops){
    return '<radialGradient id="' + id + '" cx="50%" cy="40%" r="65%">' + stops.map(function(s){ return '<stop offset="' + s[0] + '" stop-color="' + s[1] + '"/>'; }).join('') + '</radialGradient>';
  }
  var DEFS = '<svg width="0" height="0" style="position:absolute;width:0;height:0;overflow:hidden" aria-hidden="true" focusable="false"><defs>'
    + lin('lbRust',  [[0,'#ffb766'],[.55,'#e8641a'],[1,'#8e3512']])
    + lin('lbRustD', [[0,'#c9561c'],[1,'#5b1f0a']])
    + lin('lbSteel', [[0,'#e6edf4'],[.5,'#8f9aa8'],[1,'#3b434e']])
    + lin('lbSteelD',[[0,'#8d98a6'],[1,'#262c34']])
    + lin('lbHaz',   [[0,'#ffe580'],[.55,'#f7b900'],[1,'#a56f00']])
    + lin('lbToxic', [[0,'#d2ff7a'],[.5,'#58c722'],[1,'#1c650b']])
    + lin('lbBone',  [[0,'#fff8e0'],[.6,'#e3cf9e'],[1,'#a08957']])
    + lin('lbBlood', [[0,'#ff8570'],[.5,'#d6281c'],[1,'#74100a']])
    + lin('lbGlass', [[0,'#a6f2ff'],[.5,'#3292b6'],[1,'#0c3a53']])
    + lin('lbFlame', [[0,'#fff6b0'],[.45,'#ffb31f'],[1,'#f0501a']])
    + lin('lbMeat',  [[0,'#ff938a'],[.5,'#cc342b'],[1,'#7a1411']])
    + lin('lbSand',  [[0,'#e0cf9a'],[.5,'#ab9558'],[1,'#6c5a30']])
    + lin('lbBrick', [[0,'#e07a42'],[.5,'#a8481f'],[1,'#5f230d']])
    + lin('lbFish',  [[0,'#6c2a10'],[.4,'#e8641a'],[1,'#ffd9a3']])
    + lin('lbSkin',  [[0,'#f6d3a8'],[.55,'#dca46c'],[1,'#a06e3c']])
    + lin('lbPeel',  [[0,'#fff08a'],[.55,'#f6c71a'],[1,'#b98600']])
    + lin('lbVisor', [[0,'#2c4a3a'],[1,'#07130c']])
    + lin('lbToxG',  [[0,'#b6ff5a'],[1,'#134d08']])
    + rad('lbLens',  [[0,'#3d7a91'],[.7,'#123646'],[1,'#07161e']])
    + '</defs></svg>';

  var I = {};

  /* PvP kills: crosshair */
  I.pvp_kills = V(
    '<circle class="a-spin-slow" cx="32" cy="32" r="29" fill="none" stroke="#ff8a3d" stroke-width="1.6" stroke-dasharray="4 6" opacity=".7"/>'
    + '<circle cx="32" cy="32" r="19" fill="#1a0f0a" stroke="#0f0907" stroke-width="8"/>'
    + '<circle cx="32" cy="32" r="19" fill="none" stroke="url(#lbRust)" stroke-width="4.4"/>'
    + '<g class="a-pulse">'
    + ['M32 3V17', 'M32 47V61', 'M3 32H17', 'M47 32H61'].map(function(d){ return '<path d="' + d + '" stroke="#0f0907" stroke-width="7"/><path d="' + d + '" stroke="#bcc6d1" stroke-width="3.6"/>'; }).join('')
    + '</g>'
    + '<circle class="a-dot" cx="32" cy="32" r="5" fill="url(#lbBlood)" stroke="#0f0907" stroke-width="1.6"/>'
    + '<circle cx="30.4" cy="30.4" r="1.4" fill="#fff" opacity=".75"/>');

  /* K/D: balance, skull on one pan, tombstone on the other */
  I.kd = V(
    '<rect x="29" y="12" width="6" height="40" fill="url(#lbSteel)" ' + O + '/>'
    + '<path d="M15 59l6-8h22l6 8z" fill="url(#lbRust)" ' + O + '/>'
    + '<g class="a-tilt">'
    + '<path d="M12 17L4 38M12 17L20 38M52 17L44 38M52 17L60 38" stroke="#0f0907" stroke-width="3.6" fill="none"/>'
    + '<path d="M12 17L4 38M12 17L20 38M52 17L44 38M52 17L60 38" stroke="#c4ced9" stroke-width="1.5" fill="none"/>'
    + '<rect x="5" y="11" width="54" height="7" rx="3.5" fill="url(#lbRust)" ' + O + '/>'
    + '<path d="M2 38h20c0 6-4.5 9-10 9S2 44 2 38z" fill="url(#lbSteel)" ' + O + '/>'
    + '<path d="M42 38h20c0 6-4.5 9-10 9s-10-3-10-9z" fill="url(#lbSteel)" ' + O + '/>'
    + '<circle cx="12" cy="31.5" r="6.2" fill="url(#lbBone)" ' + T + '/>'
    + '<circle cx="9.8" cy="31" r="1.6" fill="#0f0907"/><circle cx="14.2" cy="31" r="1.6" fill="#0f0907"/>'
    + '<path d="M9.5 36h5" stroke="#0f0907" stroke-width="1.4"/>'
    + '<path d="M46.5 38v-8a5.5 5.5 0 0 1 11 0v8z" fill="url(#lbSteelD)" ' + T + '/>'
    + '<path d="M52 31v5M49.6 33.2h4.8" stroke="#e6edf4" stroke-width="1.2"/>'
    + '</g>'
    + '<circle cx="32" cy="9.5" r="4.6" fill="url(#lbHaz)" ' + O + '/>');

  /* Headshot %: head profile with a red reticle on the skull */
  I.hs_pct = V(
    '<path d="M14 58V45C8 41 6 33 8 25 11 13 21 6 32 6c12 0 21 8 21 20l5 10c1 2-.5 4-3 4h-2v5c0 3-2 4-5 4h-5v9z" fill="url(#lbSteelD)" ' + O + '/>'
    + '<path d="M45 24l5 .5" stroke="#0f0907" stroke-width="2.2"/>'
    + '<path d="M16 30c0-8 6-14 14-15" stroke="#e6edf4" stroke-width="1.6" fill="none" opacity=".35"/>'
    + '<g class="a-pulse">'
    + '<circle cx="31" cy="23" r="11" fill="rgba(15,9,7,.55)" stroke="#0f0907" stroke-width="6.5"/>'
    + '<circle cx="31" cy="23" r="11" fill="none" stroke="#ff4a35" stroke-width="3"/>'
    + '<path d="M31 6v9M31 31v9M14 23h9M39 23h9" stroke="#0f0907" stroke-width="5.6"/>'
    + '<path d="M31 6v9M31 31v9M14 23h9M39 23h9" stroke="#ffb18f" stroke-width="2.2"/>'
    + '<circle cx="31" cy="23" r="3.4" fill="url(#lbBlood)" stroke="#0f0907" stroke-width="1.3"/>'
    + '</g>');

  /* Deaths: skull */
  I.deaths = V(
    '<g class="a-skull">'
    + '<path d="M32 5C18 5 8 14 8 27c0 8 4 13 10 16v9c0 3 2 5 5 5h18c3 0 5-2 5-5v-9c6-3 10-8 10-16C56 14 46 5 32 5z" fill="url(#lbBone)" ' + O + '/>'
    + '<path d="M38 6l-4 8 5 6-4 7" stroke="#0f0907" stroke-width="1.5" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
    + '<ellipse cx="22" cy="29" rx="7" ry="8" fill="#0f0907"/><ellipse cx="42" cy="29" rx="7" ry="8" fill="#0f0907"/>'
    + '<circle class="a-eye" cx="22" cy="30" r="3" fill="#9dff3a"/><circle class="a-eye" cx="42" cy="30" r="3" fill="#9dff3a"/>'
    + '<path d="M32 35l-4 9h8z" fill="#0f0907"/>'
    + '<path d="M26 46v11M32 47v10M38 46v11" stroke="#0f0907" stroke-width="2"/>'
    + '<path d="M13 22c2-6 7-10 12-11" stroke="#fff" stroke-width="2" fill="none" opacity=".55" stroke-linecap="round"/>'
    + '</g>');

  /* Longest kill: sniper scope with mil-dots and a far target */
  I.longest = V(
    '<circle cx="32" cy="32" r="29" fill="url(#lbSteel)" ' + O + '/>'
    + '<circle cx="32" cy="32" r="23.5" fill="url(#lbLens)" stroke="#0f0907" stroke-width="3"/>'
    + '<g class="a-pulse">'
    + '<path d="M32 10v9M32 45v9M10 32h9M45 32h9" stroke="#0f0907" stroke-width="3.4"/>'
    + '<path d="M32 10v22M32 32v22M10 32h22M32 32h22" stroke="#ff9a4d" stroke-width="1.2"/>'
    + '<path d="M32 10v9M32 45v9M10 32h9M45 32h9" stroke="#ff9a4d" stroke-width="2"/>'
    + [38, 43, 48].map(function(y){ return '<circle cx="32" cy="' + y + '" r="1.1" fill="#ffb066"/>'; }).join('')
    + [38, 43, 48].map(function(x){ return '<circle cx="' + x + '" cy="32" r="1.1" fill="#ffb066"/>'; }).join('')
    + [16, 21, 26].map(function(x){ return '<circle cx="' + x + '" cy="32" r="1.1" fill="#ffb066"/>'; }).join('')
    + '</g>'
    + '<g class="a-glint"><circle cx="44" cy="19" r="4.6" fill="#f4efe4" stroke="#0f0907" stroke-width="1.2"/><circle cx="44" cy="19" r="2.8" fill="#d6281c"/><circle cx="44" cy="19" r="1" fill="#fff"/></g>'
    + '<path d="M15 24a19 19 0 0 1 9-9" stroke="#fff" stroke-width="2.2" fill="none" opacity=".5" stroke-linecap="round"/>'
    + '<path d="M32 5.5v3M32 55.5v3M5.5 32h3M55.5 32h3" stroke="#0f0907" stroke-width="1.6"/>');

  /* Scientist kills: hazmat suit with respirator and toxic visor */
  I.npc = V(
    '<g class="a-bob">'
    + '<path d="M11 58V31C11 16 20 6 32 6s21 10 21 25v27z" fill="url(#lbHaz)" ' + O + '/>'
    + '<path d="M32 6v9M11 44h8M53 44h-8" stroke="#0f0907" stroke-width="1.6"/>'
    + '<rect x="17" y="18" width="30" height="20" rx="9" fill="#0f0907"/>'
    + '<rect x="19.5" y="20.5" width="25" height="15" rx="7" fill="url(#lbVisor)"/>'
    + '<g class="a-glow"><ellipse cx="26" cy="28.500" rx="3.800" ry="4.600" fill="url(#lbToxic)"/><ellipse cx="38" cy="28.500" rx="3.800" ry="4.600" fill="url(#lbToxic)"/>'
    + '<circle cx="26" cy="29" r="1.500" fill="#0f0907"/><circle cx="38" cy="29" r="1.500" fill="#0f0907"/></g>'
    + '<path d="M22 23c3-2 8-2.600 12-2.200" stroke="#fff" stroke-width="1.8" fill="none" opacity=".55" stroke-linecap="round"/>'
    + '<circle cx="19" cy="48" r="5.4" fill="url(#lbSteelD)" ' + T + '/><circle cx="45" cy="48" r="5.4" fill="url(#lbSteelD)" ' + T + '/>'
    + '<circle cx="32" cy="46" r="9" fill="url(#lbSteel)" ' + O + '/>'
    + '<path d="M27 43h10M26.500 46h11M27 49h10" stroke="#0f0907" stroke-width="1.6"/>'
    + '</g>');

  /* Helis: patrol helicopter, spinning rotor */
  I.heli = V(
    '<g class="a-heli">'
    + '<path d="M38 29L60 25l1 8-23 5z" fill="url(#lbSteelD)" ' + O + '/>'
    + '<path d="M54 26l3-10h5l-1 12z" fill="url(#lbRust)" ' + O + '/>'
    + '<path d="M7 37C7 28 17 23 27 23c10 0 16 5 16 13 0 8-7 12-17 12S7 45 7 37z" fill="url(#lbSteel)" ' + O + '/>'
    + '<path d="M9.500 36C9.500 29.500 16 26 23.500 26L24 39H9.500z" fill="url(#lbGlass)" ' + T + '/>'
    + '<path d="M13 29.500c2-1.500 5-2.200 8-2.400" stroke="#fff" stroke-width="1.6" fill="none" opacity=".7" stroke-linecap="round"/>'
    + '<path d="M26 41h15" stroke="#e8641a" stroke-width="3.2" stroke-linecap="round"/>'
    + '<rect x="25" y="16" width="4.500" height="8" fill="url(#lbSteelD)" stroke="#0f0907" stroke-width="1.4"/>'
    + '<circle class="a-blink" cx="61" cy="22" r="2" fill="#ff3b2a"/>'
    + '<path d="M9 55h31M15 48v7M33 48v7" stroke="#0f0907" stroke-width="4.600" stroke-linecap="round"/>'
    + '<path d="M9 55h31M15 48v7M33 48v7" stroke="#9aa5b2" stroke-width="2" stroke-linecap="round"/>'
    + '<g class="a-spin"><path d="M59 24v14" stroke="#0f0907" stroke-width="4" stroke-linecap="round"/><path d="M59 24v14" stroke="#cdd6e0" stroke-width="2" stroke-linecap="round"/></g>'
    + '</g>'
    + '<ellipse class="a-disc" cx="27.500" cy="14.500" rx="25" ry="2.800" fill="#cfe0f0" opacity=".2"/>'
    + '<g class="a-rotor"><path d="M2 14.500h51" stroke="#0f0907" stroke-width="5.200" stroke-linecap="round"/><path d="M2 14.500h51" stroke="#d3dbe4" stroke-width="3" stroke-linecap="round"/></g>'
    + '<circle cx="27.500" cy="14.500" r="3.600" fill="url(#lbHaz)" ' + T + '/>');

  /* Bradleys: APC tank */
  I.bradley = V(
    '<rect x="3" y="40" width="58" height="17" rx="8.500" fill="#1b1411" ' + O + '/>'
    + '<rect x="6" y="43" width="52" height="11" rx="5.500" fill="none" stroke="#6a584c" stroke-width="2" stroke-dasharray="3 3"/>'
    + [14, 26, 38, 50].map(function(x){ return '<g class="a-wheel"><circle cx="' + x + '" cy="48.500" r="5" fill="url(#lbSteelD)" ' + T + '/><path d="M' + x + ' 45.200v6.600M' + (x - 3.300) + ' 48.500h6.600" stroke="#0f0907" stroke-width="1.400"/></g>'; }).join('')
    + '<path d="M6 41l5-13h37l11 13z" fill="url(#lbSteel)" ' + O + '/>'
    + '<path d="M14 40l3.500-8h5l-3.500 8zM24 40l3.500-8h5l-3.500 8z" fill="url(#lbHaz)" stroke="#0f0907" stroke-width="1"/>'
    + '<path d="M17 28l4-11h20l5 11z" fill="url(#lbSteelD)" ' + O + '/>'
    + '<path d="M20 25l2.500-6.500h14" stroke="#fff" stroke-width="1.400" fill="none" opacity=".4" stroke-linecap="round"/>'
    + '<ellipse cx="31" cy="16" rx="5.500" ry="2.800" fill="url(#lbRust)" ' + T + '/>'
    + '<path d="M24 17L21 5" stroke="#0f0907" stroke-width="1.600" stroke-linecap="round"/>'
    + '<g class="a-recoil"><rect x="42" y="19.500" width="18" height="5" rx="1.200" fill="url(#lbSteel)" ' + O + '/>'
    + '<rect x="58" y="17.500" width="4.500" height="9" rx="1" fill="url(#lbSteelD)" stroke="#0f0907" stroke-width="1.400"/></g>');

  /* Animals: bear paw with claws */
  I.animals = V(
    '<g class="a-paw">'
    + [[7.500, 24, -28], [20, 12.500, -10], [44, 12.500, 10], [56.500, 24, 28]].map(function(c){ return '<path d="M-3.200 1L0 -11l3.200 12z" transform="translate(' + c[0] + ' ' + c[1] + ') rotate(' + c[2] + ')" fill="url(#lbBone)" ' + T + '/>'; }).join('')
    + '<ellipse cx="11" cy="32" rx="6" ry="8" transform="rotate(-26 11 32)" fill="url(#lbRust)" ' + O + '/>'
    + '<ellipse cx="22" cy="21" rx="6.200" ry="8.200" transform="rotate(-8 22 21)" fill="url(#lbRust)" ' + O + '/>'
    + '<ellipse cx="42" cy="21" rx="6.200" ry="8.200" transform="rotate(8 42 21)" fill="url(#lbRust)" ' + O + '/>'
    + '<ellipse cx="53" cy="32" rx="6" ry="8" transform="rotate(26 53 32)" fill="url(#lbRust)" ' + O + '/>'
    + '<path d="M32 29c10 0 17 8 17 17 0 8-6 11-12 9-2.500-1-5.500-1-8 0-6 2-12-1-12-9 0-9 7-17 15-17z" fill="url(#lbRust)" ' + O + '/>'
    + '<path d="M32 37c6 0 10 5 10 10 0 4-3 5-6 4-2.500-1-5.500-1-8 0-3 1-6 0-6-4 0-5 4-10 10-10z" fill="url(#lbRustD)" ' + T + '/>'
    + '<ellipse cx="11.500" cy="32" rx="2.600" ry="3.600" transform="rotate(-26 11.500 32)" fill="url(#lbRustD)"/>'
    + '<ellipse cx="22" cy="21.500" rx="2.800" ry="3.800" transform="rotate(-8 22 21.500)" fill="url(#lbRustD)"/>'
    + '<ellipse cx="42" cy="21.500" rx="2.800" ry="3.800" transform="rotate(8 42 21.500)" fill="url(#lbRustD)"/>'
    + '<ellipse cx="52.500" cy="32" rx="2.600" ry="3.600" transform="rotate(26 52.500 32)" fill="url(#lbRustD)"/>'
    + '<path d="M20 36c3-4 8-6 13-6" stroke="#ffd0a0" stroke-width="2" fill="none" opacity=".5" stroke-linecap="round"/>'
    + '</g>');

  /* Walls destroyed: brick wall blown open */
  I.walls = V(
    '<rect x="3" y="12" width="58" height="44" rx="2" fill="url(#lbBrick)" ' + O + '/>'
    + '<path d="M3 23h58M3 34h58M3 45h58M19 12v11M35 12v11M51 12v11M11 23v11M27 23v11M43 23v11M59 23v11M19 34v11M35 34v11M51 34v11M11 45v11M27 45v11M43 45v11M59 45v11" stroke="#3a1608" stroke-width="1.700" fill="none"/>'
    + '<path d="M5 14h54" stroke="#ffc08a" stroke-width="1.200" opacity=".55"/>'
    + '<polygon points="' + star(32, 35, 25, 15, 9, .3) + '" fill="#1a0d08" opacity=".78"/>'
    + '<g class="a-blast"><polygon points="' + star(32, 35, 21, 11, 9, .3) + '" fill="url(#lbFlame)" ' + O + '/>'
    + '<polygon points="' + star(32, 35, 12.500, 6.500, 8, .8) + '" fill="#fff0a0"/>'
    + '<circle cx="32" cy="35" r="4" fill="#fff"/></g>'
    + '<g class="a-debris"><rect x="47" y="4" width="10" height="6.500" rx="1" transform="rotate(24 52 7)" fill="url(#lbBrick)" ' + T + '/></g>'
    + '<g class="a-debris2"><rect x="5" y="3" width="8" height="5.500" rx="1" transform="rotate(-20 9 6)" fill="url(#lbBrick)" ' + T + '/></g>');

  /* Rockets: rocket with flame (tilted) */
  I.rockets = V(
    '<g transform="translate(32 32) rotate(40) scale(.86) translate(-32 -32)">'
    + '<g class="a-shake">'
    + '<g class="a-flame"><path d="M24 45h16c0 9-5 15-8 19-3-4-8-10-8-19z" fill="url(#lbFlame)" ' + O + '/>'
    + '<path d="M28 45h8c0 6-2 10-4 13-2-3-4-7-4-13z" fill="#fff6c0"/></g>'
    + '<path d="M22 34L10 52l12-4zM42 34l12 18-12-4z" fill="url(#lbRust)" ' + O + '/>'
    + '<path d="M32 4C41 12 43 22 43 34v13H21V34C21 22 23 12 32 4z" fill="url(#lbSteel)" ' + O + '/>'
    + '<path d="M32 4c3 3 6 6 8 12H24c2-6 5-9 8-12z" fill="url(#lbBlood)" ' + O + '/>'
    + '<path d="M21 38h22v5H21z" fill="url(#lbHaz)" stroke="#0f0907" stroke-width="1.400"/>'
    + '<circle cx="32" cy="27" r="5.600" fill="url(#lbGlass)" ' + O + '/>'
    + '<path d="M26 20c-1 6-1 14 0 20" stroke="#fff" stroke-width="1.800" fill="none" opacity=".5" stroke-linecap="round"/>'
    + '</g></g>'
    + '<circle class="a-spark" cx="9" cy="57" r="2" fill="#ffb31f"/><circle class="a-spark2" cx="15" cy="60" r="1.500" fill="#ffd96a"/>');

  /* C4: charge with timer, blinking LED, wire and spark */
  I.c4 = V(
    '<path d="M16 17C16 7 31 4 40 8c5 2 9 2 12 0" stroke="#0f0907" stroke-width="4.600" fill="none" stroke-linecap="round"/>'
    + '<path d="M16 17C16 7 31 4 40 8c5 2 9 2 12 0" stroke="#ff4a2a" stroke-width="2.200" fill="none" stroke-linecap="round"/>'
    + '<rect x="11" y="15" width="10" height="11" rx="1.500" fill="url(#lbSteel)" ' + O + '/>'
    + '<rect x="6" y="24" width="52" height="31" rx="4" fill="url(#lbSand)" ' + O + '/>'
    + '<path d="M9 27h46" stroke="#fff" stroke-width="1.500" opacity=".3"/>'
    + '<path d="M6 46h52v5a4 4 0 0 1-4 4H10a4 4 0 0 1-4-4z" fill="#1b1411" ' + T + '/>'
    + '<path d="M10 55l5-9h6l-5 9zM22 55l5-9h6l-5 9zM34 55l5-9h6l-5 9zM46 55l5-9h4l-5 9z" fill="url(#lbHaz)"/>'
    + '<rect x="10" y="28.500" width="31" height="14" rx="2" fill="#0a1208" ' + T + '/>'
    + '<text x="25.500" y="39.500" text-anchor="middle" font-family="Consolas,Menlo,monospace" font-size="11" font-weight="700" fill="#7dff3a">00:05</text>'
    + '<circle class="a-ledglow" cx="49" cy="35" r="7" fill="#ff3b2a" opacity=".35"/>'
    + '<circle cx="49" cy="35" r="4.400" fill="#4a0e0a" ' + T + '/>'
    + '<circle class="a-blink" cx="49" cy="35" r="3" fill="#ff4a35"/>'
    + '<polygon class="a-spark" points="55,3 56.500,6.500 60,8 56.500,9.500 55,13 53.500,9.500 50,8 53.500,6.500" fill="#ffd23f" stroke="#0f0907" stroke-width="1"/>');

  /* Fishing: fish with fins, bubbles and water */
  I.fishing = V(
    '<path d="M3 58q6-4 12 0t12 0 12 0 12 0" stroke="#74dcef" stroke-width="2" fill="none" opacity=".65" stroke-linecap="round"/>'
    + '<circle cx="9" cy="14" r="2.600" fill="none" stroke="#9fe6f2" stroke-width="1.400" opacity=".8"/><circle cx="14" cy="7" r="1.800" fill="none" stroke="#9fe6f2" stroke-width="1.200" opacity=".7"/>'
    + '<g class="a-flop">'
    + '<g class="a-tail"><path d="M42 25L57 12c2 10 2 30 0 40L42 39z" fill="url(#lbRustD)" ' + O + '/><path d="M47 26l8-7M47 32h8M47 38l8 7" stroke="#0f0907" stroke-width="1.200" opacity=".6"/></g>'
    + '<path d="M21 21C25 10 35 10 40 22z" fill="url(#lbRust)" ' + O + '/>'
    + '<path d="M23 43c3 9 9 10 14-3z" fill="url(#lbRust)" ' + O + '/>'
    + '<path d="M5 32C12 19 29 14 43 25v14C29 50 12 45 5 32z" fill="url(#lbFish)" ' + O + '/>'
    + '<path d="M26 25q5 3 0 8M32 24q5 3 0 8M30 33q5 3 0 8M37 28q4 3 0 7M24 36q4 3 0 7" stroke="#7a2e10" stroke-width="1.400" fill="none" stroke-linecap="round" opacity=".75"/>'
    + '<path d="M19 24c3 5 3 11 0 16" stroke="#0f0907" stroke-width="1.800" fill="none" stroke-linecap="round"/>'
    + '<path d="M20 35c6-1 10 3 8 8-6 0-9-3-8-8z" fill="url(#lbRust)" ' + T + '/>'
    + '<circle cx="13" cy="29" r="3.800" fill="#fff" ' + T + '/><circle cx="12.200" cy="29" r="2" fill="#0f0907"/><circle cx="11.600" cy="28.200" r=".7" fill="#fff"/>'
    + '<path d="M5.500 33.500l4 .8" stroke="#0f0907" stroke-width="1.600" stroke-linecap="round"/>'
    + '</g>');

  /* Oops, My Bad: banana peel */
  I.fun_oops = V(
    '<ellipse cx="32" cy="59" rx="22" ry="3" fill="#000" opacity=".4"/>'
    + '<g class="a-slip">'
    + '<path d="M28 28C16 28 8 36 4 50c-1 3 2 4 5 3 11-3 19-9 24-17z" fill="url(#lbPeel)" ' + O + '/>'
    + '<path d="M36 28c12 0 20 8 24 22 1 3-2 4-5 3-11-3-19-9-24-17z" fill="url(#lbPeel)" ' + O + '/>'
    + '<path d="M6 51l3 3M58 51l-3 3" stroke="#5a3410" stroke-width="3.600" stroke-linecap="round"/>'
    + '<path d="M26 8c-2 10-2 18 0 26h12c2-8 2-16 0-26z" fill="url(#lbBone)" ' + O + '/>'
    + '<path d="M25 31c-3 12 1 24 7 29 6-5 10-17 7-29-4 3-10 3-14 0z" fill="url(#lbPeel)" ' + O + '/>'
    + '<path d="M29 36c-1 6 0 13 3 17" stroke="#b98600" stroke-width="1.600" fill="none" stroke-linecap="round" opacity=".8"/>'
    + '<rect x="28" y="3" width="8" height="7" rx="1.500" fill="#6b3d17" ' + O + '/>'
    + '</g>'
    + '<polygon class="a-star" points="11,8 12.500,11.500 16,12 13.200,14.500 14,18 11,16 8,18 8.800,14.500 6,12 9.500,11.500" fill="#ffd23f" stroke="#0f0907" stroke-width="1"/>'
    + '<polygon class="a-star2" points="53,6 54.200,9 57.400,9.300 55,11.400 55.700,14.500 53,12.800 50.300,14.500 51,11.400 48.600,9.300 51.800,9" fill="#ffd23f" stroke="#0f0907" stroke-width="1"/>');

  /* Bandage Addict: adhesive bandage + green cross */
  I.fun_healed = V(
    '<g transform="rotate(-38 32 32)"><g class="a-wob">'
    + '<rect x="3" y="21" width="58" height="22" rx="11" fill="url(#lbSkin)" ' + O + '/>'
    + [[10, 27], [10, 37], [15, 32], [54, 27], [54, 37], [49, 32]].map(function(p){ return '<circle cx="' + p[0] + '" cy="' + p[1] + '" r="1.500" fill="#6a4320"/>'; }).join('')
    + '<rect x="21" y="21" width="22" height="22" fill="#f7f3ea" ' + O + '/>'
    + '<path d="M24 27h16M24 32h16M24 37h16" stroke="#cfc3ac" stroke-width="1.300"/>'
    + '<circle cx="32" cy="32" r="4.200" fill="url(#lbBlood)" opacity=".92"/>'
    + '<path d="M6 25h10" stroke="#fff" stroke-width="1.600" opacity=".5" stroke-linecap="round"/>'
    + '</g></g>'
    + '<g class="a-plus"><path d="M49 41v18M40 50h18" stroke="#0f0907" stroke-width="8" stroke-linecap="round"/><path d="M49 42v16M41 50h16" stroke="#6fe03a" stroke-width="4.600" stroke-linecap="round"/></g>'
    + '<circle class="a-twinkle" cx="12" cy="11" r="2.200" fill="#ffd23f"/>');

  /* Downed Again: knocked-down survivor with blood and down chevrons */
  I.fun_wounded = V(
    '<path d="M3 58h58" stroke="#0f0907" stroke-width="3.600" stroke-linecap="round"/><path d="M3 58h58" stroke="#8a5a3a" stroke-width="1.600" stroke-linecap="round"/>'
    + '<ellipse cx="22" cy="57" rx="10" ry="2.200" fill="url(#lbBlood)" opacity=".9"/>'
    + '<g class="a-crawl">'
    + '<path d="M26 41L12 46 5 54M28 43l-6 11" stroke="#0f0907" stroke-width="9.500" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
    + '<path d="M26 41L12 46 5 54M28 43l-6 11" stroke="url(#lbSteelD)" stroke-width="5.600" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
    + '<path d="M41 32l10 11 8 4M39 34l5 13 1 8" stroke="#0f0907" stroke-width="9" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
    + '<path d="M41 32l10 11 8 4M39 34l5 13 1 8" stroke="url(#lbRust)" stroke-width="5.200" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
    + '<circle cx="59.500" cy="47.500" r="3.400" fill="url(#lbSkin)" ' + T + '/><circle cx="45.500" cy="55.500" r="3.400" fill="url(#lbSkin)" ' + T + '/>'
    + '<path d="M42 30L26 41" stroke="#0f0907" stroke-width="12" stroke-linecap="round"/><path d="M42 30L26 41" stroke="#e8641a" stroke-width="8" stroke-linecap="round"/>'
    + '<circle cx="48" cy="21" r="7" fill="url(#lbSkin)" ' + O + '/>'
    + '<path d="M42 18c2-4 8-5 11-1" stroke="#0f0907" stroke-width="3" fill="none" stroke-linecap="round"/>'
    + '<path d="M50 20.500l3 1.200" stroke="#0f0907" stroke-width="1.400" stroke-linecap="round"/>'
    + '</g>'
    + '<path class="a-drop" d="M31 30c-2.200 3-3.200 5-3.200 6.800a3.200 3.200 0 0 0 6.400 0c0-1.800-1-3.800-3.200-6.800z" fill="url(#lbBlood)" ' + T + '/>'
    + '<g class="a-chev"><path d="M6 6l8 7 8-7" stroke="#0f0907" stroke-width="6.400" fill="none" stroke-linecap="round" stroke-linejoin="round"/><path d="M6 6l8 7 8-7" stroke="#ff4a35" stroke-width="3.400" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
    + '<path d="M6 16l8 7 8-7" stroke="#0f0907" stroke-width="6.400" fill="none" stroke-linecap="round" stroke-linejoin="round" opacity=".8"/><path d="M6 16l8 7 8-7" stroke="#ff8a3d" stroke-width="3.400" fill="none" stroke-linecap="round" stroke-linejoin="round" opacity=".9"/></g>');

  /* Cannibal King: bitten drumstick under a crown */
  I.fun_meat = V(
    '<path d="M24 42L9 57" stroke="#0f0907" stroke-width="10" stroke-linecap="round"/><path d="M24 42L9 57" stroke="url(#lbBone)" stroke-width="6" stroke-linecap="round"/>'
    + '<circle cx="6.500" cy="54.500" r="4.600" fill="url(#lbBone)" ' + O + '/><circle cx="11.500" cy="59.500" r="4.600" fill="url(#lbBone)" ' + O + '/>'
    + '<g class="a-chomp">'
    + '<path d="M25 24C32 12 46 12 52 17A6 6 0 0 0 54 26A6 6 0 0 0 56 35A6 6 0 0 0 53 44C49 54 40 55 33 51 24 47 19 38 22 31c1-3 1.500-5 3-7z" fill="url(#lbMeat)" ' + O + '/>'
    + '<path d="M30 24c6 1 9 5 8 10M26 36c5 0 8 4 8 9" stroke="#ffc2b8" stroke-width="2" fill="none" stroke-linecap="round" opacity=".7"/>'
    + '<ellipse cx="34" cy="22" rx="6" ry="3" fill="#fff" opacity=".22" transform="rotate(-20 34 22)"/>'
    + '</g>'
    + '<g transform="rotate(-12 28 12)"><g class="a-crown"><path d="M14 22L12 7l9 6 7-10 7 10 9-6-2 15z" fill="url(#lbHaz)" ' + O + '/>'
    + '<path d="M14 18h26v5H14z" fill="#b57d00" ' + T + '/>'
    + '<circle cx="12" cy="7" r="2.200" fill="url(#lbBlood)" stroke="#0f0907" stroke-width="1"/><circle cx="28" cy="3.500" r="2.400" fill="url(#lbBlood)" stroke="#0f0907" stroke-width="1"/><circle cx="44" cy="7" r="2.200" fill="url(#lbBlood)" stroke="#0f0907" stroke-width="1"/>'
    + '<circle cx="27" cy="15.500" r="2.200" fill="#56e0ff" stroke="#0f0907" stroke-width="1"/></g></g>');

  window.LB_ICONS = I;
  function mount(){
    if(document.getElementById('lbIconDefs')) return;
    var d = document.createElement('div'); d.id = 'lbIconDefs'; d.setAttribute('aria-hidden', 'true');
    d.style.cssText = 'position:absolute;width:0;height:0;overflow:hidden'; d.innerHTML = DEFS;
    (document.body || document.documentElement).insertBefore(d, (document.body || document.documentElement).firstChild);
  }
  if(document.body) mount(); else document.addEventListener('DOMContentLoaded', mount);
})();
