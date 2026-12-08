/* Holistically Hip theme
   Behaviour for the shared chrome (announcement bar, header, mega menu, drawers),
   the home page video, the product form, the AJAX cart drawer, collection
   filters and product recommendations. Markup comes from the Liquid sections. */
(() => {
  const $ = (sel, root = document) => root.querySelector(sel);
  const $$ = (sel, root = document) => [...root.querySelectorAll(sel)];
  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const theme = window.theme || { routes: {}, strings: {} };

  /* ---------- toast ---------- */
  let toastTimer;
  function toast(msg) {
    const t = $("[data-toast]");
    if (!t) return;
    t.textContent = msg;
    t.classList.add("is-on");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => t.classList.remove("is-on"), 3200);
  }

  /* ---------- announcement bar ---------- */
  function initAnnouncements() {
    $$("[data-announce]").forEach((bar) => {
      const msgs = $$(".announce__msg", bar);
      if (msgs.length < 2 || reduceMotion) return;
      let i = 0;
      setInterval(() => {
        msgs[i].setAttribute("aria-hidden", "true");
        i = (i + 1) % msgs.length;
        msgs[i].setAttribute("aria-hidden", "false");
      }, 4500);
    });
  }

  /* ---------- header ---------- */
  function initHeader() {
    const header = $(".site-header");
    if (!header) return;
    const onScroll = () => header.classList.toggle("is-scrolled", window.scrollY > 4);
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });

    // Mega menus: hover on desktop, focus for keyboard.
    $$("[data-mega]", header).forEach((item) => {
      const link = $(".nav__link", item);
      let t;
      const open = () => { clearTimeout(t); item.classList.add("is-open"); link.setAttribute("aria-expanded", "true"); };
      const close = () => { t = setTimeout(() => { item.classList.remove("is-open"); link.setAttribute("aria-expanded", "false"); }, 120); };
      item.addEventListener("mouseenter", open);
      item.addEventListener("mouseleave", close);
      item.addEventListener("focusin", open);
      item.addEventListener("focusout", (e) => { if (!item.contains(e.relatedTarget)) close(); });
      item.addEventListener("keydown", (e) => { if (e.key === "Escape") { close(); link.focus(); } });
    });
  }

  /* ---------- drawers (menu, cart, search, filters) ---------- */
  let openEl = null;
  let lastFocus = null;
  function closeDrawer() {
    if (!openEl) return;
    openEl.classList.remove("is-open");
    openEl.setAttribute("aria-hidden", "true");
    $$(`[aria-controls="${openEl.id}"]`).forEach((b) => b.setAttribute("aria-expanded", "false"));
    $("[data-scrim]")?.classList.remove("is-open");
    document.body.classList.remove("is-locked");
    openEl = null;
    lastFocus?.focus();
  }
  function openDrawer(id) {
    const el = document.getElementById(id);
    if (!el) return;
    if (openEl && openEl !== el) closeDrawer();
    if (!openEl) lastFocus = document.activeElement;
    openEl = el;
    el.classList.add("is-open");
    el.setAttribute("aria-hidden", "false");
    $$(`[aria-controls="${id}"]`).forEach((b) => b.setAttribute("aria-expanded", "true"));
    $("[data-scrim]")?.classList.add("is-open");
    document.body.classList.add("is-locked");
    const target = $("input[type=search]", el) || $("a, button, input", el);
    setTimeout(() => target?.focus(), 50);
  }
  function initDrawers() {
    document.addEventListener("click", (e) => {
      const opener = e.target.closest("[data-open]");
      if (opener && document.getElementById(opener.dataset.open)) {
        e.preventDefault();
        openDrawer(opener.dataset.open);
        return;
      }
      if (e.target.closest("[data-close]") || e.target.matches("[data-scrim]")) closeDrawer();
    });
    document.addEventListener("keydown", (e) => { if (e.key === "Escape") closeDrawer(); });
  }

  /* ---------- home page video ---------- */
  function initHeroVideo() {
    const video = $("[data-hero-video]");
    const toggle = $("[data-hero-toggle]");
    if (!video) return;
    // Respect reduced motion and data saver: the still image stays in place.
    if (reduceMotion || navigator.connection?.saveData) return;

    const small = window.matchMedia("(max-width: 759px)");
    let userPaused = false;

    const load = () => {
      // Large or high-density screens get the biggest file; others the 1920px one.
      const wide = window.innerWidth * (window.devicePixelRatio || 1) > 2200;
      let size = small.matches ? "mobile" : wide ? "hd" : "desktop";
      if (!video.dataset[size + "Mp4"]) size = "desktop";
      if (video.dataset.loaded === size) return;
      video.dataset.loaded = size;
      video.classList.remove("is-playing");
      const webm = video.dataset[size + "Webm"];
      const mp4 = video.dataset[size + "Mp4"];
      video.innerHTML =
        (webm ? `<source src="${webm}" type="video/webm">` : "") +
        (mp4 ? `<source src="${mp4}" type="video/mp4">` : "");
      video.load();
      if (!userPaused) video.play().catch(() => {});
    };
    const setToggle = (paused) => {
      toggle.setAttribute("aria-pressed", String(paused));
      toggle.setAttribute("aria-label", paused ? toggle.dataset.playLabel : toggle.dataset.pauseLabel);
      $('[data-icon="pause"]', toggle).hidden = paused;
      $('[data-icon="play"]', toggle).hidden = !paused;
    };

    video.addEventListener("playing", () => { video.classList.add("is-playing"); if (toggle) toggle.hidden = false; });
    toggle?.addEventListener("click", () => {
      userPaused = !video.paused;
      if (userPaused) video.pause(); else video.play().catch(() => {});
      setToggle(userPaused);
    });
    // Stop decoding while the hero is scrolled out of view.
    new IntersectionObserver(([entry]) => {
      if (userPaused) return;
      if (entry.isIntersecting) video.play().catch(() => {}); else video.pause();
    }).observe(video);
    small.addEventListener("change", load);
    load();
  }

  /* ---------- cart ---------- */
  function formatMoney(cents) {
    try {
      return new Intl.NumberFormat(document.documentElement.lang || "en-CA", {
        style: "currency",
        currency: theme.currency || "CAD",
      }).format(cents / 100);
    } catch {
      return `$${(cents / 100).toFixed(2)}`;
    }
  }

  async function cartRequest(url, body) {
    const res = await fetch(`${url}.js`, {
      method: "POST",
      headers: { "Content-Type": "application/json", Accept: "application/json" },
      body: JSON.stringify({ ...body, sections: "cart-drawer", sections_url: window.location.pathname }),
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(data.description || data.message || theme.strings.error);
    return data;
  }

  function renderCart(sections) {
    const html = sections && sections["cart-drawer"];
    if (!html) return;
    const fresh = new DOMParser().parseFromString(html, "text/html").getElementById("cart-drawer");
    const current = document.getElementById("cart-drawer");
    if (!fresh || !current) return;
    current.innerHTML = fresh.innerHTML;
    setCount(fresh.dataset.count);
  }

  function setCount(count) {
    $$("[data-cart-count]").forEach((el) => {
      el.textContent = count;
      el.hidden = Number(count) === 0;
    });
    $$("[data-cart-button]").forEach((el) => {
      el.setAttribute("aria-label", el.dataset.labelTemplate.replace("[count]", count));
    });
  }

  async function addToCart(id, quantity, button) {
    button?.setAttribute("aria-busy", "true");
    if (button) button.disabled = true;
    try {
      const data = await cartRequest(theme.routes.cartAdd, { items: [{ id: Number(id), quantity: Number(quantity) || 1 }] });
      renderCart(data.sections);
      openDrawer("cart-drawer");
    } catch (err) {
      toast(err.message);
    } finally {
      button?.removeAttribute("aria-busy");
      if (button) button.disabled = false;
    }
  }

  function initCart() {
    // Quantity buttons and remove links inside the cart drawer and cart page.
    document.addEventListener("click", async (e) => {
      const change = e.target.closest("[data-line-change]");
      if (change) {
        e.preventDefault();
        const container = change.closest("[data-cart-lines]");
        container?.classList.add("is-busy");
        try {
          const data = await cartRequest(theme.routes.cartChange, {
            line: Number(change.dataset.line),
            quantity: Number(change.dataset.quantity),
          });
          if (document.body.classList.contains("template-cart")) { window.location.reload(); return; }
          renderCart(data.sections);
        } catch (err) {
          toast(err.message);
          container?.classList.remove("is-busy");
        }
        return;
      }
      const quick = e.target.closest("[data-quick-add]");
      if (quick) {
        e.preventDefault();
        addToCart(quick.dataset.quickAdd, 1, quick);
      }
    });
  }

  /* ---------- quantity steppers ---------- */
  function initQuantity() {
    document.addEventListener("click", (e) => {
      const step = e.target.closest("[data-step]");
      if (!step) return;
      const input = $("input", step.closest(".qty"));
      if (!input) return;
      const min = Number(input.min) || 1;
      input.value = Math.max(min, (parseInt(input.value, 10) || min) + Number(step.dataset.step));
    });
  }

  /* ---------- product form ---------- */
  function initProductForms() {
    $$("[data-product-form]").forEach((root) => {
      const json = $("[data-product-json]", root);
      const form = $("form[action*='/cart/add']", root);
      if (!json || !form) return;
      const product = JSON.parse(json.textContent);
      const idInput = $('input[name="id"]', form);
      const selects = $$("[data-option]", root);
      const button = $("[data-add-btn]", root);
      const priceEl = $("[data-price]", root);

      const update = () => {
        const values = selects.map((s) => s.value);
        const variant = product.variants.find((v) => v.options.every((o, i) => o === values[i]));
        if (!variant) {
          button.disabled = true;
          button.textContent = theme.strings.unavailable;
          return;
        }
        idInput.value = variant.id;
        button.disabled = !variant.available;
        button.textContent = variant.available ? theme.strings.addToBag : theme.strings.soldOut;
        if (priceEl) {
          const sale = variant.compare_at_price > variant.price;
          priceEl.innerHTML =
            `<span${sale ? ' class="is-sale"' : ""}>${formatMoney(variant.price)}</span>` +
            (sale ? ` <s>${formatMoney(variant.compare_at_price)}</s>` : "");
        }
        if (variant.featured_media) {
          const media = $(`[data-media-id="${variant.featured_media.id}"]`, root);
          media?.scrollIntoView({ behavior: reduceMotion ? "auto" : "smooth", block: "nearest", inline: "start" });
        }
        const url = new URL(window.location.href);
        url.searchParams.set("variant", variant.id);
        window.history.replaceState({}, "", url);
      };
      selects.forEach((s) => s.addEventListener("change", update));

      form.addEventListener("submit", (e) => {
        e.preventDefault();
        const qty = $('input[name="quantity"]', form);
        addToCart(idInput.value, qty ? qty.value : 1, button);
      });
    });
  }

  /* ---------- collection filters and sorting ---------- */
  function initFilters() {
    $$("[data-filter-form]").forEach((form) => {
      const go = () => {
        const params = new URLSearchParams();
        for (const [key, value] of new FormData(form)) if (value !== "") params.append(key, value);
        window.location.search = params.toString();
      };
      form.addEventListener("submit", (e) => { e.preventDefault(); go(); });
      $$("[data-sort]").forEach((s) => { if (s.form === form) s.addEventListener("change", go); });
    });
  }

  /* ---------- product recommendations ---------- */
  function initRecommendations() {
    $$("[data-recommendations]").forEach(async (el) => {
      try {
        const res = await fetch(el.dataset.url);
        const doc = new DOMParser().parseFromString(await res.text(), "text/html");
        const fresh = doc.querySelector("[data-recommendations]");
        if (fresh && fresh.querySelector(".card")) {
          el.innerHTML = fresh.innerHTML;
          el.hidden = false;
        }
      } catch {
        /* leave the section hidden */
      }
    });
  }

  initAnnouncements();
  initHeader();
  initDrawers();
  initHeroVideo();
  initCart();
  initQuantity();
  initProductForms();
  initFilters();
  initRecommendations();
})();
