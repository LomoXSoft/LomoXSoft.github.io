(function () {
  var languageLink = document.querySelector(".idioma");
  function preserveSection() {
    languageLink.hash = window.location.hash;
  }
  if (languageLink) {
    preserveSection();
    window.addEventListener("hashchange", preserveSection);
  }

  if (typeof fetch !== "function") return;

  var badges = document.querySelectorAll("[data-release-repo]");
  var timeoutMs = 8000;

  function versionLabel(tag) {
    if (typeof tag !== "string") return "";
    var name = tag.trim();
    if (!name) return "";
    return /^v/i.test(name) ? name : "v" + name;
  }

  function load(badge) {
    var repo = badge.getAttribute("data-release-repo") || "";
    var parts = repo.split("/");
    if (parts.length !== 2 || !parts[0] || !parts[1]) return;

    var url = "https://api.github.com/repos/"
      + encodeURIComponent(parts[0]) + "/"
      + encodeURIComponent(parts[1]) + "/releases/latest";
    var controller = typeof AbortController === "function" ? new AbortController() : null;
    var timer = controller ? setTimeout(function () { controller.abort(); }, timeoutMs) : 0;

    try {
      fetch(url, {
        headers: { Accept: "application/vnd.github+json" },
        signal: controller ? controller.signal : undefined
      }).then(function (response) {
        if (!response.ok) throw new Error("release unavailable");
        return response.json();
      }).then(function (release) {
        var label = versionLabel(release && release.tag_name);
        if (label) badge.textContent = label;
      }).catch(function () {
        var fallbackJson = badge.getAttribute("data-release-json");
        if (!fallbackJson) return;
        fetch(fallbackJson).then(function (r) {
          return r.ok ? r.json() : null;
        }).then(function (d) {
          var lbl = versionLabel(d && (d.tag_name || d.version));
          if (lbl) badge.textContent = lbl;
        }).catch(function () {});
      }).then(function () {
        if (timer) clearTimeout(timer);
      });
    } catch (e) {
      if (timer) clearTimeout(timer);
    }
  }

  for (var i = 0; i < badges.length; i++) load(badges[i]);
})();
