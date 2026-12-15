(function () {
  "use strict";

  var currentLang = "en";
  var LANG_KEY = "huelva-lang";
  var labels = {
    en: { showing: "Showing", of: "of", photos: "photographs", entries: "entries" },
    es: { showing: "Mostrando", of: "de", photos: "fotografías", entries: "entradas" },
  };

  function lab(key) {
    return labels[currentLang][key];
  }

  function normalize(value) {
    return (value || "")
      .toString()
      .normalize("NFD")
      .replace(/[\u0300-\u036f]/g, "")
      .toLowerCase()
      .trim();
  }

  /* ------------------------------------------------------------------------
     Mobile menu
     ------------------------------------------------------------------------ */

  var menuToggle = document.querySelector(".menu-toggle");
  var mobileMenu = document.querySelector(".mobile-menu");
  var menuClose = document.querySelector(".mobile-menu__close");

  function openMenu() {
    if (!mobileMenu) return;
    document.body.classList.add("menu-open");
    if (menuToggle) menuToggle.setAttribute("aria-expanded", "true");
    if (menuClose) menuClose.focus();
  }

  function closeMenu() {
    document.body.classList.remove("menu-open");
    if (menuToggle) {
      menuToggle.setAttribute("aria-expanded", "false");
      menuToggle.focus();
    }
  }

  if (menuToggle) {
    menuToggle.addEventListener("click", function () {
      if (document.body.classList.contains("menu-open")) closeMenu();
      else openMenu();
    });
  }
  if (menuClose) menuClose.addEventListener("click", closeMenu);
  var menuBackdrop = document.querySelector(".menu-backdrop");
  if (menuBackdrop) menuBackdrop.addEventListener("click", closeMenu);
  if (mobileMenu) {
    mobileMenu.addEventListener("click", function (event) {
      if (event.target.closest("a")) closeMenu();
    });
  }
  document.addEventListener("keydown", function (event) {
    if (event.key === "Escape" && document.body.classList.contains("menu-open")) {
      closeMenu();
    }
  });

  /* ------------------------------------------------------------------------
     Reading progress
     ------------------------------------------------------------------------ */

  var progressBar = document.querySelector(".progress-bar");
  if (progressBar) {
    var updateProgress = function () {
      var top = window.scrollY || document.documentElement.scrollTop;
      var height = document.documentElement.scrollHeight - window.innerHeight;
      var ratio = height > 0 ? Math.min(1, Math.max(0, top / height)) : 0;
      progressBar.style.width = (ratio * 100).toFixed(2) + "%";
    };
    updateProgress();
    window.addEventListener("scroll", updateProgress, { passive: true });
    window.addEventListener("resize", updateProgress);
  }

  /* ------------------------------------------------------------------------
     Gallery filter
     ------------------------------------------------------------------------ */

  var galleryGrid = document.querySelector("[data-gallery]");
  var filterButtons = Array.prototype.slice.call(document.querySelectorAll("[data-filter]"));
  var galleryCount = document.querySelector("[data-gallery-count]");

  function visiblePhotos() {
    if (!galleryGrid) return [];
    return Array.prototype.slice
      .call(galleryGrid.querySelectorAll(".photo-card"))
      .filter(function (card) {
        return !card.hidden;
      });
  }

  function updateGalleryCount() {
    if (!galleryCount || !galleryGrid) return;
    var total = galleryGrid.querySelectorAll(".photo-card").length;
    galleryCount.textContent =
      lab("showing") + " " + visiblePhotos().length + " " + lab("of") + " " + total + " " + lab("photos");
  }

  filterButtons.forEach(function (button) {
    button.addEventListener("click", function () {
      var filter = button.getAttribute("data-filter");
      filterButtons.forEach(function (item) {
        item.classList.toggle("is-active", item === button);
        item.setAttribute("aria-pressed", item === button ? "true" : "false");
      });
      if (!galleryGrid) return;
      Array.prototype.forEach.call(galleryGrid.querySelectorAll(".photo-card"), function (card) {
        card.hidden = filter !== "*" && card.getAttribute("data-album") !== filter;
      });
      updateGalleryCount();
    });
  });

  updateGalleryCount();

  /* ------------------------------------------------------------------------
     Lightbox
     ------------------------------------------------------------------------ */

  var lightbox = document.getElementById("lightbox");
  var lightboxImg = document.getElementById("lightbox-img");
  var lightboxTitle = document.getElementById("lightbox-title");
  var lightboxAlbum = document.getElementById("lightbox-album");
  var lightboxLink = document.getElementById("lightbox-link");
  var lightboxClose = document.querySelector(".lightbox__close");
  var lightboxPrev = document.querySelector(".lightbox__prev");
  var lightboxNext = document.querySelector(".lightbox__next");
  var currentPhoto = 0;

  function showPhoto(index) {
    var photos = visiblePhotos();
    if (!photos.length) return;
    currentPhoto = (index + photos.length) % photos.length;
    var card = photos[currentPhoto];
    var img = card.querySelector("img");
    if (!img) return;
    if (lightboxImg) {
      lightboxImg.src = card.getAttribute("data-full") || img.src;
      lightboxImg.alt = img.alt || "";
    }
    if (lightboxTitle) lightboxTitle.textContent = card.getAttribute("data-title") || "";
    if (lightboxAlbum) lightboxAlbum.textContent = card.getAttribute("data-album-title") || "";
    if (lightboxLink) {
      var url = card.getAttribute("data-flickr");
      if (url) {
        lightboxLink.href = url;
        lightboxLink.hidden = false;
      } else {
        lightboxLink.hidden = true;
      }
    }
  }

  function openLightbox(card) {
    if (!lightbox) return;
    var photos = visiblePhotos();
    var index = photos.indexOf(card);
    currentPhoto = index < 0 ? 0 : index;
    showPhoto(currentPhoto);
    if (typeof lightbox.showModal === "function") lightbox.showModal();
    else lightbox.setAttribute("open", "");
    document.body.classList.add("lightbox-open");
  }

  function closeLightbox() {
    if (!lightbox) return;
    if (typeof lightbox.close === "function") lightbox.close();
    else lightbox.removeAttribute("open");
    document.body.classList.remove("lightbox-open");
  }

  if (galleryGrid) {
    galleryGrid.addEventListener("click", function (event) {
      var card = event.target.closest(".photo-card");
      if (card) openLightbox(card);
    });
  }

  if (lightboxClose) lightboxClose.addEventListener("click", closeLightbox);
  if (lightboxPrev) {
    lightboxPrev.addEventListener("click", function () {
      showPhoto(currentPhoto - 1);
    });
  }
  if (lightboxNext) {
    lightboxNext.addEventListener("click", function () {
      showPhoto(currentPhoto + 1);
    });
  }
  if (lightbox) {
    lightbox.addEventListener("click", function (event) {
      if (event.target === lightbox) closeLightbox();
    });
    lightbox.addEventListener("close", function () {
      document.body.classList.remove("lightbox-open");
    });
  }

  /* ------------------------------------------------------------------------
     Glossary
     ------------------------------------------------------------------------ */

  var glossaryFilters = [];

  function initGlossary(block) {
    var list = block.querySelector("[data-glossary]");
    var search = block.querySelector("[data-glossary-search]");
    var count = block.querySelector("[data-glossary-count]");
    var empty = block.querySelector("[data-glossary-empty]");
    var letterButtons = Array.prototype.slice.call(block.querySelectorAll("[data-letter]"));
    var activeLetter = "*";

    function entries() {
      if (!list) return [];
      return Array.prototype.slice.call(list.querySelectorAll(".glossary-entry"));
    }

    function filterGlossary() {
      if (!list) return;
      var query = normalize(search ? search.value : "");
      var all = entries();
      var shown = 0;
      all.forEach(function (entry) {
        var term = normalize(entry.getAttribute("data-term"));
        var text = normalize(entry.textContent);
        var matchesLetter = activeLetter === "*" || term.charAt(0) === activeLetter;
        var matchesQuery = !query || term.indexOf(query) !== -1 || text.indexOf(query) !== -1;
        var visible = matchesLetter && matchesQuery;
        entry.hidden = !visible;
        if (visible) shown += 1;
      });
      if (count) {
        count.textContent =
          lab("showing") + " " + shown + " " + lab("of") + " " + all.length + " " + lab("entries");
      }
      if (empty) empty.hidden = shown !== 0;
    }

    if (search) search.addEventListener("input", filterGlossary);

    letterButtons.forEach(function (button) {
      button.addEventListener("click", function () {
        activeLetter = button.getAttribute("data-letter");
        letterButtons.forEach(function (item) {
          item.classList.toggle("is-active", item === button);
          item.setAttribute("aria-pressed", item === button ? "true" : "false");
        });
        filterGlossary();
      });
    });

    filterGlossary();
    glossaryFilters.push(filterGlossary);
  }

  Array.prototype.forEach.call(document.querySelectorAll("[data-glossary-block]"), initGlossary);

  /* ------------------------------------------------------------------------
     Language switcher
     ------------------------------------------------------------------------ */

  var langButtons = Array.prototype.slice.call(document.querySelectorAll("[data-set-lang]"));

  function applyLanguage(lang, persist) {
    currentLang = lang === "es" ? "es" : "en";
    document.documentElement.lang = currentLang;

    Array.prototype.forEach.call(document.querySelectorAll("[data-lang-block]"), function (el) {
      el.hidden = el.getAttribute("data-lang-block") !== currentLang;
    });
    Array.prototype.forEach.call(document.querySelectorAll("[data-lang-text]"), function (el) {
      el.hidden = el.getAttribute("data-lang-text") !== currentLang;
    });
    Array.prototype.forEach.call(
      document.querySelectorAll("[data-aria-en][data-aria-es]"),
      function (el) {
        var value = el.getAttribute("data-aria-" + currentLang);
        if (value) el.setAttribute("aria-label", value);
      }
    );

    langButtons.forEach(function (button) {
      var active = button.getAttribute("data-set-lang") === currentLang;
      button.classList.toggle("is-active", active);
      button.setAttribute("aria-pressed", active ? "true" : "false");
    });

    var body = document.body;
    var title = body.getAttribute("data-title-" + currentLang);
    var description = body.getAttribute("data-description-" + currentLang);
    if (title) document.title = title;
    var meta = document.querySelector('meta[name="description"]');
    if (meta && description) meta.setAttribute("content", description);
    var ogTitle = document.querySelector('meta[property="og:title"]');
    if (ogTitle && title) ogTitle.setAttribute("content", title);
    var ogDescription = document.querySelector('meta[property="og:description"]');
    if (ogDescription && description) ogDescription.setAttribute("content", description);
    var ogLocale = document.querySelector('meta[property="og:locale"]');
    if (ogLocale) ogLocale.setAttribute("content", currentLang === "es" ? "es_ES" : "en_GB");

    var isHome = Boolean(document.getElementById("contents-en"));
    Array.prototype.forEach.call(document.querySelectorAll("[data-home-contents]"), function (link) {
      link.setAttribute("href", (isHome ? "" : "index.html") + "#contents-" + currentLang);
    });

    if (persist) {
      try {
        localStorage.setItem(LANG_KEY, currentLang);
      } catch (error) {
        /* localStorage can be unavailable on file:// in some browsers. */
      }
    }

    updateGalleryCount();
    glossaryFilters.forEach(function (fn) {
      fn();
    });
  }

  langButtons.forEach(function (button) {
    button.addEventListener("click", function () {
      applyLanguage(button.getAttribute("data-set-lang"), true);
    });
  });

  /* ------------------------------------------------------------------------
     Current page in the header (aria-current drives the visible state)
     ------------------------------------------------------------------------ */

  var here = (location.pathname.split("/").pop() || "index.html").toLowerCase();
  Array.prototype.forEach.call(document.querySelectorAll(".header-nav a, .toc-appendix a"), function (link) {
    var target = (link.getAttribute("href") || "").split("#")[0].toLowerCase();
    if (target && target === here && !link.hasAttribute("data-home-contents")) link.setAttribute("aria-current", "page");
  });

  /* ------------------------------------------------------------------------
     Lightbox keys work even when focus sits on the close or nav buttons
     ------------------------------------------------------------------------ */

  document.addEventListener("keydown", function (event) {
    if (!lightbox || !lightbox.open) return;
    if (event.key === "ArrowLeft") {
      event.preventDefault();
      showPhoto(currentPhoto - 1);
    } else if (event.key === "ArrowRight") {
      event.preventDefault();
      showPhoto(currentPhoto + 1);
    }
  });

  /* ------------------------------------------------------------------------
     Theme toggle: light / dark. Follows the system until the reader picks one.
     ------------------------------------------------------------------------ */

  var THEME_KEY = "huelva-theme";
  var rootEl = document.documentElement;
  var systemQuery = window.matchMedia ? window.matchMedia("(prefers-color-scheme: dark)") : null;
  var themeButton = null;

  function isDark() {
    var explicit = rootEl.getAttribute("data-theme");
    if (explicit === "dark" || explicit === "light") return explicit === "dark";
    return Boolean(systemQuery && systemQuery.matches);
  }

  function renderTheme() {
    if (!rootEl.hasAttribute("data-theme")) rootEl.setAttribute("data-theme", isDark() ? "dark" : "light");
    if (themeButton) themeButton.setAttribute("aria-pressed", isDark() ? "true" : "false");
  }

  function setTheme(mode, persist) {
    rootEl.setAttribute("data-theme", mode);
    renderTheme();
    if (persist) {
      try {
        localStorage.setItem(THEME_KEY, mode);
      } catch (error) {
        /* Storage can be blocked; the choice then lasts for this page only. */
      }
    }
  }

  var storedTheme = null;
  try {
    storedTheme = localStorage.getItem(THEME_KEY);
  } catch (error) {
    storedTheme = null;
  }
  if (storedTheme === "light" || storedTheme === "dark") {
    rootEl.setAttribute("data-theme", storedTheme);
  }

  var headerActions = document.querySelector(".header-actions");
  if (headerActions) {
    themeButton = document.createElement("button");
    themeButton.type = "button";
    themeButton.className = "theme-toggle";
    themeButton.setAttribute("data-aria-en", "Dark theme");
    themeButton.setAttribute("data-aria-es", "Tema oscuro");
    themeButton.setAttribute("aria-label", "Dark theme");
    themeButton.innerHTML =
      '<svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true" focusable="false">' +
      '<circle cx="12" cy="12" r="8.25" fill="none" stroke="currentColor" stroke-width="1.6"/>' +
      '<path d="M12 3.75a8.25 8.25 0 0 1 0 16.5z" fill="currentColor"/></svg>';
    themeButton.addEventListener("click", function () {
      setTheme(isDark() ? "light" : "dark", true);
    });
    headerActions.insertBefore(themeButton, headerActions.querySelector(".lang-switch"));
    renderTheme();
    if (systemQuery && systemQuery.addEventListener) {
      systemQuery.addEventListener("change", function () {
        if (rootEl.getAttribute("data-theme") !== "dark" && rootEl.getAttribute("data-theme") !== "light") {
          renderTheme();
        }
      });
    }
  }

  /* ------------------------------------------------------------------------
     Top section index: keep the current chapter in view
     ------------------------------------------------------------------------ */

  function centerCurrentSection() {
    var list = document.querySelector(".section-strip__list");
    var current = list && list.querySelector('[aria-current="page"]');
    if (!list || !current) return;
    var target = current.offsetLeft - (list.clientWidth - current.offsetWidth) / 2;
    list.scrollLeft = Math.max(0, target);
  }

  var stored = null;
  try {
    stored = localStorage.getItem(LANG_KEY);
  } catch (error) {
    stored = null;
  }
  var hashed = location.hash === "#contents-es" ? "es" : location.hash === "#contents-en" ? "en" : null;
  applyLanguage(hashed || (stored === "es" ? "es" : "en"), false);
  centerCurrentSection();
  langButtons.forEach(function (button) {
    button.addEventListener("click", centerCurrentSection);
  });
})();
