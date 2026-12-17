/**
 * @module search
 * @description Alpine.js component for the full-text search modal. Supports
 * Pagefind as the primary backend with a fallback to Sphinx's built-in
 * search. Provides keyboard navigation (arrow keys, Enter, Escape),
 * a native dialog, and the ``/`` and ``Ctrl+K`` / ``⌘K`` shortcuts. API objects
 * from ``_static/lumina-symbols.json`` (written at build time from the Sphinx
 * domains) are matched by name and listed before the full-text results.
 */

import DOMPurify from "dompurify";
import { t } from "./utils/i18n.js";

const EXCERPT_CONFIG = { ALLOWED_TAGS: ["mark"], ALLOWED_ATTR: [] };
/* If Pagefind hasn't initialized in this many ms, give up and fall back to
   the Sphinx search page so the modal doesn't sit on "Loading…" forever. */
const PAGEFIND_LOAD_TIMEOUT_MS = 5000;
/* Number of recent queries to memoize. Pagefind is fast but not free, and
   users routinely retype the same query when navigating around. */
const QUERY_CACHE_LIMIT = 10;
/* Symbol matches shown above the full-text results. */
const SYMBOL_LIMIT = 5;

/**
 * Rank API symbols by name: exact names and qualified suffixes first, then
 * name prefixes, then any part of the qualified name; shorter names win ties.
 *
 * @param {Array} symbols — Entries prepared by ``_loadSymbols()``.
 * @param {string} query — The trimmed search text.
 * @param {string} scope — Selected section; empty means all documentation.
 * @returns {Array} Result entries for the modal.
 */
function matchSymbols(symbols, query, scope) {
  const q = query.toLowerCase().replaceAll("#", ".");
  const ranked = [];
  for (const symbol of symbols) {
    if (scope && symbol.section !== scope) continue;
    let rank;
    if (symbol.base === q || symbol.qualified === q || symbol.qualified.endsWith("." + q)) rank = 0;
    else if (symbol.lower.startsWith(q)) rank = 1;
    else if (symbol.full.includes(q)) rank = 2;
    else continue;
    ranked.push([rank, symbol.lower.length, symbol]);
  }
  ranked.sort((a, b) => a[0] - b[0] || a[1] - b[1]);
  return ranked.slice(0, SYMBOL_LIMIT).map(([, , symbol]) => ({
    title: symbol.name,
    url: symbol.url,
    excerpt: "",
    breadcrumb: symbol.prefix ? t("{kind} in {prefix}", { kind: symbol.kind, prefix: symbol.prefix }) : symbol.kind,
    isHeading: false,
    isSymbol: true,
  }));
}

/**
 * Factory for the search modal Alpine component.
 * Registered as ``Alpine.data("searchModal", searchModal)``.
 *
 * **Properties:**
 *
 * - ``query`` *(string)* — Current search input value.
 * - ``results`` *(Array)* — Symbol, page and heading links in keyboard navigation order.
 * - ``scope`` *(string)* — Selected section; empty means all documentation.
 * - ``scopes`` *(Array)* — Section names available in the index.
 * - ``searching`` *(boolean)* — Whether the current query is pending.
 * - ``selectedIndex`` *(number)* — Index of the keyboard-highlighted result.
 * - ``loaded`` *(boolean)* — Whether the search engine has been initialized.
 * - ``error`` *(string|null)* — Error message, if search initialization failed.
 * - ``backend`` *(string)* — Search backend: ``"pagefind"`` or ``"sphinx"``.
 *
 * **Methods:**
 *
 * - ``init()`` — Sets up keyboard shortcuts and trigger buttons.
 * - ``toggle()`` — Opens or closes the modal.
 * - ``openModal()`` — Opens the modal, loads the search engine on first use.
 * - ``close()`` — Closes the modal and restores focus.
 * - ``search()`` — Runs a search query and populates results.
 * - ``moveDown()`` — Moves keyboard selection down.
 * - ``moveUp()`` — Moves keyboard selection up.
 * - ``goToSelected()`` — Navigates to the selected result.
 * - ``rememberQuery()`` — Stores the query for ``sphinx_highlight.js`` on the next page.
 *
 * @function searchModal
 * @returns {object} Alpine.js component data.
 */
export default function searchModal() {
  // Thousands of entries on API sites; kept outside Alpine's reactive state.
  let symbols = [];
  let pending;
  return {
    query: "",
    results: [],
    scope: "",
    scopes: [],
    searching: false,
    _requestId: 0,
    selectedIndex: 0,
    loaded: false,
    error: null,
    pagefind: null,
    _trigger: null,
    _resultCache: new Map(),
    _shownKey: null,
    backend:
      document.querySelector('meta[name="lumina-search-backend"]')?.content ||
      "pagefind",
    baseUrl:
      document.querySelector('meta[name="lumina-base-url"]')?.content || "/",

    async init() {
      document.querySelectorAll("[data-search-trigger]").forEach((btn) => {
        btn.addEventListener("click", () => this.toggle(btn));
      });

      // A result on the current page only changes the hash; close so the target shows,
      // and mark the stored terms now instead of on the next page opened.
      window.addEventListener("hashchange", () => this.highlightOnPage());

      // "/" shortcut — open search when not typing in an input
      document.addEventListener("keydown", (e) => {
        if (e.key !== "/") return;
        if (this.$root.open) return;
        const tag = document.activeElement?.tagName;
        const editable = document.activeElement?.isContentEditable;
        if (tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT" || editable) return;
        e.preventDefault();
        this.openModal();
      });

      // Platform-aware kbd badge
      const platform = navigator.userAgentData?.platform ?? navigator.platform ?? "";
      const isMac = /mac|iphone|ipod|ipad/i.test(platform);
      document.querySelectorAll("[data-search-shortcut]").forEach((el) => {
        el.textContent = isMac ? "⌘K" : "Ctrl+K";
      });
    },

    toggle(trigger) {
      this.$root.open ? this.close() : this.openModal(trigger);
    },

    async openModal(trigger) {
      if (this.$root.open) return;
      this._trigger = trigger || document.activeElement;
      this.query = "";
      this.scope = "";
      this.searching = false;
      this._requestId++;
      this.results = [];
      this._shownKey = null;
      this.selectedIndex = 0;
      this.error = null;

      this.$root.showModal();
      await this.$nextTick();
      this.$refs.searchInput?.focus();

      if (!this.loaded) {
        await this.loadSearchEngine();
      }
      if (this.$root.open) await this.search();
    },

    close() {
      this._requestId++;
      if (this.$root.open) this.$root.close();
      this._trigger?.focus();
      this._trigger = null;
    },

    async loadSearchEngine() {
      await Promise.all([this._loadPagefind(), this._loadSymbols()]);
      this.loaded = true;
    },

    async _loadSymbols() {
      try {
        const url = new URL(`${this.baseUrl}_static/lumina-symbols.json`, document.baseURI);
        const response = await fetch(url, { signal: AbortSignal.timeout(PAGEFIND_LOAD_TIMEOUT_MS) });
        if (!response.ok) return;
        const data = await response.json();
        symbols = data.symbols.map(([name, prefix, kind, page, anchor]) => {
          const [uri, section] = data.pages[page];
          const lower = name.toLowerCase();
          const base = lower.split("(", 1)[0];
          const owner = prefix ? prefix.toLowerCase() + "." : "";
          return {
            name,
            prefix,
            kind: data.kinds[kind],
            section,
            url: this.baseUrl + uri + (anchor ? "#" + anchor : ""),
            lower,
            base,
            qualified: owner + base,
            full: owner + lower,
          };
        });
      } catch {
        // Full-text search still works without symbols.
        symbols = [];
      }
    },

    async _loadPagefind() {
      if (this.backend !== "pagefind") return;
      try {
        const pagefindUrl = new URL(
          `${this.baseUrl}_pagefind/pagefind.js`,
          document.baseURI,
        ).href;
        const initialize = async () => {
          const engine = await import(pagefindUrl);
          await engine.init();
          // Older indexes can still provide full-text search without filters.
          let scopes = [];
          try {
            const filters = await engine.filters();
            scopes = Object.keys(filters.section || {});
          } catch {}
          return { engine, scopes };
        };
        let timer;
        const timeout = new Promise((_, reject) => {
          timer = setTimeout(
            () => reject(new Error("Pagefind load timed out")),
            PAGEFIND_LOAD_TIMEOUT_MS,
          );
        });
        try {
          const { engine, scopes } = await Promise.race([initialize(), timeout]);
          this.pagefind = engine;
          this.scopes = scopes;
        } finally {
          clearTimeout(timer);
        }
      } catch (e) {
        this.pagefind = null;
        this.scopes = [];
      }
    },

    async search() {
      const query = this.query.trim();
      const scope = this.scope;
      const key = JSON.stringify([query, scope]);
      // Opening the modal and the debounced input can both search for the same
      // text. Re-running it must not reset a selection the reader already moved.
      if (key === this._shownKey && this.results.length) return;
      // Enter, the debounced input and modal initialization can overlap.
      if (pending?.key === key && pending.id === this._requestId) return pending.promise;
      const id = ++this._requestId;
      const promise = this._runSearch(query, scope, key, id);
      pending = { key, id, promise };
      try {
        await promise;
      } finally {
        if (pending?.id === id) pending = null;
      }
    },

    async _runSearch(query, scope, key, requestId) {
      this.error = null;
      this._shownKey = null;
      this.selectedIndex = 0;
      this.searching = false;
      this.results = [];
      if (!query || !this.loaded) return;

      const cached = this._resultCache.get(key);
      if (cached) {
        this.error = null;
        this.results = cached;
        this._shownKey = key;
        return;
      }

      this.searching = true;
      this.error = null;
      try {
        let results;
        if (this.backend === "pagefind" && this.pagefind) {
          const search = await this.pagefind.search(query, {
            filters: scope ? { section: scope } : {},
          });
          const fragments = await Promise.allSettled(
            search.results.slice(0, 10).map((r) => r.data()),
          );
          const data = fragments.filter((r) => r.status === "fulfilled").map((r) => r.value);
          if (fragments.length && !data.length) throw fragments[0].reason;
          results = data.flatMap((r) => {
            const page = {
              title: r.meta?.title || t("Untitled"),
              url: r.url,
              excerpt: DOMPurify.sanitize(r.excerpt, EXCERPT_CONFIG),
              breadcrumb: r.meta?.breadcrumb || "",
              isHeading: false,
            };
            const headings = (r.sub_results || [])
              .filter((sub) => sub.anchor && sub.anchor.element !== "h1")
              .slice(0, 3)
              .map((sub) => ({
                title: sub.title,
                url: sub.url,
                excerpt: DOMPurify.sanitize(sub.excerpt, EXCERPT_CONFIG),
                breadcrumb: "",
                isHeading: true,
              }));
            return [page, ...headings];
          });
          results = [...matchSymbols(symbols, query, scope), ...results];
          if (data.length === fragments.length) this._cacheResults(key, results);
        } else {
          if (this.backend === "pagefind") {
            this.error = t("Instant search is unavailable. Use Sphinx search below.");
          }
          results = [...matchSymbols(symbols, query, scope), ...this.fallbackResults(query)];
        }
        if (requestId !== this._requestId || query !== this.query.trim() || scope !== this.scope) return;
        this.results = results;
        this._shownKey = key;
      } catch {
        if (requestId !== this._requestId || query !== this.query.trim() || scope !== this.scope) return;
        this.error = t("Instant search is unavailable. Sphinx search covers all docs.");
        this.results = [...matchSymbols(symbols, query, scope), ...this.fallbackResults(query)];
        this._shownKey = key;
      } finally {
        if (requestId === this._requestId) this.searching = false;
      }
    },

    fallbackResults(query) {
      return [{
        title: t('Search for "{query}"', { query }),
        // Sphinx's search link is search/ under dirhtml, search.html otherwise.
        url: (document.querySelector('link[rel="search"]')?.getAttribute("href") || this.baseUrl + "search.html") +
          "?q=" + encodeURIComponent(query),
        excerpt: t("Open Sphinx search results page"),
        breadcrumb: "",
        isHeading: false,
      }];
    },

    searchAll() {
      this.scope = "";
      this.search();
      this.$refs.searchInput?.focus();
    },

    _cacheResults(query, results) {
      // Evict the oldest entry (Map keeps insertion order) before inserting
      // the new one so the cache stays bounded.
      if (this._resultCache.size >= QUERY_CACHE_LIMIT) {
        const oldest = this._resultCache.keys().next().value;
        this._resultCache.delete(oldest);
      }
      this._resultCache.set(query, results);
    },

    moveDown() {
      if (this.selectedIndex < this.results.length - 1) this.selectedIndex++;
      this.scrollToSelected();
    },

    moveUp() {
      if (this.selectedIndex > 0) this.selectedIndex--;
      this.scrollToSelected();
    },

    scrollToSelected() {
      this.$nextTick(() => {
        this.$root.querySelectorAll("[data-search-result]")[this.selectedIndex]
          ?.scrollIntoView({ block: "nearest" });
      });
    },

    highlightOnPage() {
      if (this.$root.open) this.close();
      // sphinx_highlight.js declares a top-level const, not a window property.
      if (typeof SphinxHighlight !== "undefined") SphinxHighlight.highlightSearchWords();
    },

    /* Sphinx's sphinx_highlight.js marks these terms on the page that opens next,
       the same hand-off its own search page uses. */
    rememberQuery(url, event) {
      try {
        localStorage.setItem("sphinx_highlight_terms", this.query.trim());
      } catch {
        // Highlighting is optional when storage is blocked.
      }
      // Following the current fragment again does not fire hashchange.
      if (event?.ctrlKey || event?.metaKey || event?.shiftKey || event?.altKey) return;
      if (location.hash && new URL(url, document.baseURI).href === location.href) {
        this.highlightOnPage();
      }
    },

    async goToSelected() {
      // Flush the debounce before following a result. A later edit or close
      // while the request runs cancels this navigation.
      const search = this.search();
      const requestId = this._requestId;
      await search;
      if (!this.$root.open || requestId !== this._requestId) return;
      if (this._shownKey !== JSON.stringify([this.query.trim(), this.scope])) return;
      const result = this.results[this.selectedIndex];
      if (!result) return;
      this.rememberQuery(result.url);
      window.location.href = result.url;
    },
  };
}
