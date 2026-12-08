/* Canzify: the first script of every page of the built website (scripts/site_pages.mjs puts it there).
   1. It marks the page as "scripts are on". Each built page carries its own text as plain HTML (a song's lyrics, a
      rules page), for readers without scripts: search engines, chat apps, a store's checker. With scripts on, the
      app draws the same page itself, so the plain copy is hidden from the first moment (styles.css: html.js .plain).
   2. The plain addresses (/song/<id>/, /privacy/, /support/ ...) are the same app as the home page: the address is
      turned into the app's own, /#/song/<id>, before anything else runs. The page is not loaded again: only the
      address changes, so every file the app asks for afterwards is found at the top of the site. */
(function () {
  try { document.documentElement.classList.add("js"); } catch (e) {}
  try {
    var m = location.pathname.match(/^\/(song\/[^\/]+|legal|terms|privacy|content|imprint|support|delete-account)\/?$/);
    if (m && !location.hash) history.replaceState(null, "", "/#/" + m[1]);
  } catch (e) {}
})();
