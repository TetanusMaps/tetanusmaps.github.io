// Steam sign-in feature flag. While `enabled` is false the site behaves exactly as before:
// no button, no network calls, nothing extra loaded.
//
// To go live after the Worker is deployed (see steam-login-worker/README.md):
//   enabled: true
//   api: the Worker URL, no trailing slash, e.g.
//        "https://tetanus-steam-login.<account>.workers.dev"   (phase 1)
//        "https://login.tetanus.gg"                            (phase 2)
window.TETANUS_AUTH = {
  enabled: false,
  api: "https://tetanus-steam-login.tetanus-rust.workers.dev"
};
