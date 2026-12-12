/* Category icons: original inline SVGs drawn for TETANUS (no third-party assets, no attribution needed). */
(function(){
  var S = function(body){ return '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">' + body + '</svg>'; };
  var F = function(body){ return '<svg viewBox="0 0 24 24" aria-hidden="true" fill="currentColor">' + body + '</svg>'; };
  window.LB_ICONS = {
    // crosshair
    pvp_kills: S('<g class="a-pulse"><circle cx="12" cy="12" r="7"/><path d="M12 2v4M12 18v4M2 12h4M18 12h4"/><circle cx="12" cy="12" r="1.6" fill="currentColor"/></g>'),
    // balance scales
    kd: S('<g class="a-tilt"><path d="M12 3v17M7 20h10M5 7h14"/><path d="M5 7l-3 6a3 3 0 0 0 6 0zM19 7l-3 6a3 3 0 0 0 6 0z"/><circle cx="12" cy="4" r="1"/></g>'),
    // head with target
    hs_pct: S('<path d="M8 21v-3.2A7 7 0 1 1 17.5 9l1.8 2.2-1.8 1.3V15a2 2 0 0 1-2 2h-1.5v4"/><g class="a-pulse"><circle cx="12.5" cy="9.5" r="3"/><circle cx="12.5" cy="9.5" r="0.9" fill="currentColor"/></g>'),
    // tombstone
    deaths: S('<g class="a-bob"><path d="M6 21V10a6 6 0 0 1 12 0v11z"/><path d="M12 8v6M9.5 10.5h5"/></g><path d="M3 21h18"/>'),
    // scope
    longest: S('<g class="a-pulse"><circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="3.2"/><path d="M12 1.5V6M12 18v4.5M1.5 12H6M18 12h4.5"/></g>'),
    // hazmat mask
    npc: S('<g class="a-bob"><path d="M6 10a6 6 0 0 1 12 0v3l-2 2v3a2 2 0 0 1-2 2h-4a2 2 0 0 1-2-2v-3l-2-2z"/><circle cx="9.5" cy="10.5" r="1.7"/><circle cx="14.5" cy="10.5" r="1.7"/><path d="M10.5 17h3"/></g>'),
    // helicopter
    heli: S('<g class="a-rotor"><path d="M3 5h15"/></g><path d="M10.5 5v2.5"/><path d="M5 10.5a4 4 0 0 1 4-3h4a5 5 0 0 1 5 5v1H6.5A1.5 1.5 0 0 1 5 12z"/><path d="M18 12.5l3.5-1.5M21.5 9.5v3"/><path d="M7 17h10M9 13.5V17M15 13.5V17"/>'),
    // tank
    bradley: S('<g class="a-rumble"><rect x="3" y="14" width="18" height="6" rx="3"/><path d="M6 14v-3h9v3M15 12l6-1.5"/><circle cx="7" cy="17" r="1" fill="currentColor"/><circle cx="12" cy="17" r="1" fill="currentColor"/><circle cx="17" cy="17" r="1" fill="currentColor"/></g>'),
    // bear paw
    animals: F('<g class="a-step"><ellipse cx="12" cy="15.5" rx="5" ry="4.2"/><ellipse cx="5.8" cy="11" rx="2" ry="2.5"/><ellipse cx="9.3" cy="7.2" rx="2" ry="2.5"/><ellipse cx="14.7" cy="7.2" rx="2" ry="2.5"/><ellipse cx="18.2" cy="11" rx="2" ry="2.5"/></g>'),
    // broken wall
    walls: S('<g class="a-shake"><path d="M3 5h18v14H3z"/><path d="M3 9.7h18M3 14.3h18M9 5v4.7M15 9.7v4.6M9 14.3V19"/><path d="M11 4l1.5 3-2 2.5 2 2.5-1.5 3 1.5 2.5-1 2.5" stroke-width="1.5"/></g>'),
    // rocket
    rockets: S('<g class="a-shake"><path d="M12 2c3 2.5 4.5 6 4.5 10l-2 3h-5l-2-3C7.5 8 9 4.5 12 2z"/><circle cx="12" cy="9" r="1.6"/><path d="M7.5 12L4.5 16l3-.5M16.5 12l3 4-3-.5"/><path class="a-flicker" d="M10 18l2 4 2-4"/></g>'),
    // C4 charge
    c4: S('<g><rect x="3.5" y="9" width="17" height="11" rx="1.5"/><path d="M7 9V6.5h10V9M12 6.5V4"/><circle class="a-blink" cx="12" cy="4" r="1.3" fill="currentColor"/><path d="M7 13h10M7 16.5h6"/></g>'),
    // fish
    fishing: S('<g class="a-wiggle"><path d="M3 12c3-4.5 7-6.5 11-6.5 3.5 0 6 2.8 7 6.5-1 3.7-3.5 6.5-7 6.5-4 0-8-2-11-6.5z"/><path d="M3 12L1 8.5v7z" fill="currentColor"/><circle cx="16.5" cy="10.5" r="0.9" fill="currentColor"/><path d="M10 6.5c1 2 1 9 0 11"/></g>'),
    // banana peel
    fun_oops: S('<g class="a-slip"><path d="M12 3c.8 0 1.2.6 1.2 1.4 0 4 1.5 7.5 4.5 9.8 1.6 1.2 3.3 1.8 4.3 2-.6 1.3-2.3 2-3.8 1.6-1.2 2.2-3.7 3.2-6.2 3.2s-5-1-6.2-3.2c-1.5.4-3.2-.3-3.8-1.6 1-.2 2.7-.8 4.3-2C9.3 11.9 10.8 8.4 10.8 4.4 10.8 3.6 11.2 3 12 3z"/><path d="M12 6.5v10"/></g>'),
    // bandage
    fun_healed: S('<g class="a-wobble"><rect x="2.5" y="8" width="19" height="8" rx="4" transform="rotate(-30 12 12)"/><rect x="9.5" y="9.5" width="5" height="5" rx="1" transform="rotate(-30 12 12)"/></g>'),
    // crawling figure
    fun_wounded: S('<g class="a-crawl"><circle cx="17.5" cy="6" r="2"/><path d="M15.5 9.5l-4 2-3 3.5H4"/><path d="M11.5 11.5l1.5 4.5h4l2 3M8.5 15l-2 4"/></g><path d="M3 21h18"/>'),
    // drumstick with crown
    fun_meat: S('<g class="a-chomp"><path d="M9 3l1.5 2 2-2 2 2 1.5-2 .3 2.6-7.6 0z"/><path d="M15.8 9.2a4.3 4.3 0 0 1 .2 8.2l-5.3 3.2a1.9 1.9 0 0 1-2.6-2.6l3.2-5.3a4.3 4.3 0 0 1 4.5-3.5z"/><path d="M6.2 17.6l-1.4 1.4M7.6 19l-1.4 1.4"/></g>'),
  };
})();
