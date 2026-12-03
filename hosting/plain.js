/* Canzify: the website's plain addresses (/song/<id>/, /privacy/, /support/ ...) are the same app as the home page.
   This file is loaded first on those pages only (scripts/site_pages.mjs writes them) and turns the plain address into
   the app's own, /#/song/<id>, before anything else runs. The page is not loaded again: only the address changes,
   so every file the app asks for afterwards is found at the top of the site. */
(function () {
  try {
    var m = location.pathname.match(/^\/(song\/[^\/]+|legal|terms|privacy|content|imprint|support|delete-account)\/?$/);
    if (m && !location.hash) history.replaceState(null, "", "/#/" + m[1]);
  } catch (e) {}
})();
