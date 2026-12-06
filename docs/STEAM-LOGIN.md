# Steam sign-in (feature-flagged)

The site has an optional "Sign in through Steam" button (top right) and a "Your stats" card on the leaderboard.
It is **off** until `assets/auth-config.js` says `enabled: true` and `api` points at the sign-in Worker.

* Worker code, deploy steps, tokens and secrets: `steam-login-worker/README.md` (separate folder, not part of this repo).
* What the site keeps about a signed-in player: SteamID64, display name, avatar URL. See `privacy/index.html`.
* Files: `assets/auth-config.js` (flag), `assets/auth.js` + `assets/auth.css` (button, session), `leaderboard/leaderboard.js` (Your stats, row highlight),
  `privacy/index.html`.
* With the flag off, no extra requests are made and no button is rendered.
