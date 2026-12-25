// Homekeep Lists panel. Plain web component: no build step.

const STYLE = `
  :host { display: block; min-height: 100%; box-sizing: border-box;
          color: var(--primary-text-color); background: var(--primary-background-color);
          font-family: var(--paper-font-body1_-_font-family, inherit); }
  header { display: flex; align-items: center; gap: 8px; height: 56px; padding: 0 12px;
           background: var(--app-header-background-color, var(--primary-color));
           color: var(--app-header-text-color, var(--text-primary-color)); }
  header h1 { flex: 1; min-width: 0; font-size: 20px; font-weight: 400; margin: 0;
              overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  header button, header a { background: none; border: none; color: inherit; cursor: pointer; padding: 0;
                  width: 44px; height: 44px; border-radius: 50%; display: grid; place-items: center; }
  header button:hover, header a:hover { background: rgba(255,255,255,0.12); }
  main { padding: 16px; }
  button:focus-visible, a:focus-visible, input:focus-visible { outline: 2px solid var(--primary-color); outline-offset: 2px; }
  header button:focus-visible, header a:focus-visible { outline-color: currentColor; outline-offset: -4px; }
  h2 { font-size: 14px; font-weight: 500; text-transform: uppercase; letter-spacing: 0.04em;
       color: var(--secondary-text-color); margin: 8px 4px; }

  .btn { font: inherit; font-weight: 500; min-height: 44px; padding: 0 20px; border: none; border-radius: 8px;
         display: inline-flex; align-items: center; justify-content: center; gap: 8px; cursor: pointer;
         background: none; color: var(--primary-color); white-space: nowrap; }
  .btn.primary { background: var(--primary-color); color: var(--text-primary-color); }
  .btn.danger { color: var(--error-color); }
  .btn.danger-fill { background: var(--error-color); color: var(--text-primary-color); }
  .btn:disabled { opacity: 0.5; cursor: default; }
  input[type=text] { font: inherit; padding: 8px 12px; border-radius: 8px; min-height: 44px; min-width: 0;
                     box-sizing: border-box; border: 1px solid var(--divider-color);
                     background: var(--card-background-color); color: var(--primary-text-color); }

  .toolbar { display: flex; justify-content: flex-end; margin-bottom: 16px; }
  .grid { display: grid; gap: 12px; grid-template-columns: repeat(auto-fill, minmax(140px, 1fr)); }
  .tile { display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 8px;
          aspect-ratio: 1; min-width: 0; padding: 12px; box-sizing: border-box; cursor: pointer;
          background: var(--card-background-color); color: var(--primary-text-color);
          border: 1px solid var(--divider-color); border-radius: var(--ha-card-border-radius, 12px);
          box-shadow: var(--ha-card-box-shadow, none); font: inherit; text-align: center; }
  .tile:hover { border-color: var(--primary-color); }
  .tile ha-icon { --mdc-icon-size: 48px; color: var(--primary-color); }
  .tile .name { font-size: 16px; line-height: 1.25; width: 100%; overflow: hidden; overflow-wrap: anywhere;
                display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; }
  .tile .sub { font-size: 13px; color: var(--secondary-text-color); }

  .columns { display: grid; grid-template-columns: minmax(0, 3fr) minmax(0, 2fr); gap: 16px; align-items: start; }
  @media (max-width: 700px) { .columns { grid-template-columns: minmax(0, 1fr); gap: 0; } }
  .card { background: var(--card-background-color); border-radius: var(--ha-card-border-radius, 12px);
          box-shadow: var(--ha-card-box-shadow, none);
          border: 1px solid var(--divider-color); overflow: hidden; margin-bottom: 16px; }
  .row { display: flex; align-items: center; min-height: 52px; box-sizing: border-box;
         border-top: 1px solid var(--divider-color); }
  .row:first-child { border-top: none; }
  .row.busy { opacity: 0.5; }
  .row .box { display: grid; place-items: center; width: 52px; height: 52px; flex: none; cursor: pointer; }
  .row input[type=checkbox] { width: 22px; height: 22px; accent-color: var(--primary-color); margin: 0; cursor: pointer; }
  .row .main { flex: 1; min-width: 0; align-self: stretch; display: flex; align-items: center; gap: 16px;
               text-align: left; background: none; border: none; padding: 8px 0; font: inherit; color: inherit; }
  .row button.main { cursor: pointer; }
  .row .main > span { min-width: 0; overflow-wrap: anywhere; }
  .row .main.pad { padding-left: 16px; }
  .row .sub { display: block; font-size: 13px; color: var(--secondary-text-color); margin-top: 2px; }
  .row .main svg { flex: none; color: var(--primary-color); }
  .row .del { flex: none; display: grid; place-items: center; width: 44px; height: 44px; margin: 0 4px; padding: 0;
              background: none; border: none; border-radius: 50%; cursor: pointer; color: var(--secondary-text-color); }
  .row .del:hover { color: var(--error-color); }
  .row .del svg { width: 20px; height: 20px; }
  form.line { display: flex; gap: 8px; padding: 12px; width: 100%; box-sizing: border-box; }
  form.line input { flex: 1; }
  .more { display: flex; justify-content: center; border-top: 1px solid var(--divider-color); }
  .empty { padding: 16px; color: var(--secondary-text-color); }
  .none { text-align: center; padding: 48px 16px; color: var(--secondary-text-color); }
  .none p { margin: 0 0 16px; }
  .error { color: var(--error-color); padding: 12px 16px; }

  dialog { width: min(440px, calc(100vw - 32px)); max-height: calc(100dvh - 32px); overflow: auto; box-sizing: border-box;
           padding: 20px 24px 16px; border: none; background: var(--card-background-color); color: var(--primary-text-color);
           border-radius: var(--ha-dialog-border-radius, 16px); box-shadow: 0 8px 24px rgba(0,0,0,0.3); }
  dialog::backdrop { background: rgba(0,0,0,0.4); }
  dialog h3 { margin: 0 0 16px; font-size: 18px; font-weight: 500; overflow-wrap: anywhere; }
  dialog p { margin: 0 0 16px; color: var(--secondary-text-color); }
  dialog .error { padding: 0; margin: 0 0 12px; color: var(--error-color); }
  dialog label { display: block; font-size: 14px; color: var(--secondary-text-color); margin-bottom: 16px; }
  dialog label input { display: block; width: 100%; margin-top: 4px; }
  .icons { display: grid; grid-template-columns: repeat(auto-fill, minmax(44px, 1fr)); gap: 4px; margin: 4px 0 12px; }
  .icons button { display: grid; place-items: center; height: 44px; padding: 0; border-radius: 8px; cursor: pointer;
                  border: 2px solid transparent; background: none; color: var(--primary-text-color); }
  .icons button:hover { background: var(--secondary-background-color); }
  .icons button[aria-pressed=true] { border-color: var(--primary-color); color: var(--primary-color); }
  .iconline { display: flex; align-items: flex-end; gap: 12px; }
  .iconline label { flex: 1; }
  .iconline ha-icon { --mdc-icon-size: 32px; color: var(--primary-color); margin-bottom: 22px; }
  .actions { display: flex; gap: 8px; }
  .actions .spacer { flex: 1; }
`;

const ICON_BACK = "M20,11V13H8L13.5,18.5L12.08,19.92L4.16,12L12.08,4.08L13.5,5.5L8,11H20Z";
const ICON_MENU = "M3,6H21V8H3V6M3,11H21V13H3V11M3,16H21V18H3V16Z";
const ICON_DELETE = "M19,4H15.5L14.5,3H9.5L8.5,4H5V6H19M6,19A2,2 0 0,0 8,21H16A2,2 0 0,0 18,19V7H6V19Z";
const ICON_EDIT = "M20.71,7.04C21.1,6.65 21.1,6 20.71,5.63L18.37,3.29C18,2.9 17.35,2.9 16.96,3.29L15.12,5.12L18.87,8.87M3,17.25V21H6.75L17.81,9.93L14.06,6.18L3,17.25Z";
const ICON_PRINT = "M18,3H6V7H18M19,12A1,1 0 0,1 18,11A1,1 0 0,1 19,10A1,1 0 0,1 20,11A1,1 0 0,1 19,12M16,19H8V14H16M19,8H5A3,3 0 0,0 2,11V17H6V21H18V17H22V11A3,3 0 0,0 19,8Z";
const ICON_PLUS = "M19,13H13V19H11V13H5V11H11V5H13V11H19V13Z";
const ICON_CHECK = "M21,7L9,19L3.5,13.5L4.91,12.09L9,16.17L19.59,5.59L21,7Z";

const DEFAULT_ICON = "mdi:format-list-checks";
const ICONS = [
  ["format-list-checks", "List"], ["cart", "Shopping cart"], ["basket", "Basket"], ["store", "Store"],
  ["warehouse", "Warehouse"], ["food-apple", "Groceries"], ["fridge", "Fridge"], ["bottle-wine", "Drinks"],
  ["pill", "Pharmacy"], ["hammer", "Tools"], ["home", "Home"], ["broom", "Cleaning"],
  ["flower", "Garden"], ["paw", "Pets"], ["baby-carriage", "Baby"], ["tshirt-crew", "Clothes"],
  ["bag-suitcase", "Packing"], ["airplane", "Travel"], ["car", "Car"], ["tent", "Camping"],
  ["gift", "Gifts"], ["party-popper", "Party"], ["school", "School"], ["briefcase", "Work"],
  ["book-open-variant", "Books"], ["movie-open", "Movies"], ["gamepad-variant", "Games"], ["star", "Star"],
];
const HISTORY_STEP = 30;
const PRINT_LINK_LASTS = 60 * 60; // seconds

const svg = (path) =>
  `<svg viewBox="0 0 24 24" width="24" height="24" fill="currentColor" aria-hidden="true"><path d="${path}"></path></svg>`;
const esc = (value) =>
  String(value).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);
// The Android app. Before version 2026.12.4 it can't open a page of its own server in the
// browser from a normal link, and nothing happens. It does pass on "intent:" links.
const inAndroidApp = () =>
  Boolean(window.externalAppV2 || window.externalApp) ||
  (/Android/.test(navigator.userAgent) && /Home Assistant\//.test(navigator.userAgent));
const browserLink = (url) => {
  if (!inAndroidApp()) return `href="${esc(url)}" target="_blank" rel="noopener"`;
  const { protocol, host, pathname, search } = new URL(url);
  const intent = `scheme=${protocol.slice(0, -1)};action=android.intent.action.VIEW;category=android.intent.category.BROWSABLE`;
  return `href="${esc(`intent://${host}${pathname}${search}#Intent;${intent};end`)}"`;
};
const sameName = (a, b) => a.toLowerCase() === b.toLowerCase();

class HomekeepListsPanel extends HTMLElement {
  constructor() {
    super();
    this._listId = null; // null on the page with all lists
    this._lists = null;
    this._list = null; // { id, name, icon, items, history }
    this._canEdit = false; // the server enforces it too
    this._error = null;
    this._draft = ""; // text in the "add an item" box
    this._renaming = null; // { uid, name } of the item being edited
    this._busy = new Set(); // rows waiting for the server
    this._historyShown = HISTORY_STEP;
    this._print = null; // { listId, url, at }: signed link to the printable page
    this._dialog = null; // { kind: "new" | "edit" | "delete" | "clear", name, icon, error, saving }
  }

  // Home Assistant sets these

  set hass(hass) {
    const first = !this._hass;
    this._hass = hass;
    if (first) {
      this._applyUrl();
      this._load();
    }
    this._subscribe();
  }

  set narrow(narrow) {
    this._narrow = narrow;
    this._render();
  }

  connectedCallback() {
    this._onVisible ??= () => {
      if (document.visibilityState === "visible") this._refreshSoon();
    };
    this._onPop ??= () => {
      if (!window.location.pathname.startsWith("/homekeep-lists")) return;
      this._applyUrl();
      this._load();
    };
    document.addEventListener("visibilitychange", this._onVisible);
    // The app's WebView doesn't always report visibility changes; these cover it.
    window.addEventListener("focus", this._onVisible);
    window.addEventListener("pageshow", this._onVisible);
    window.addEventListener("popstate", this._onPop);
    window.addEventListener("location-changed", this._onPop); // tapping Lists in the sidebar
    // Safety net in case a live update is ever missed.
    this._pollTimer = setInterval(this._onVisible, 60000);
    if (!this.shadowRoot) {
      const root = this.attachShadow({ mode: "open" });
      // The dialog sits outside the page, so a live update can't close it.
      root.innerHTML = `<style>${STYLE}</style><div id="page"></div><dialog aria-labelledby="dlg-title"></dialog>`;
      root.addEventListener("click", (e) => this._onClick(e));
      root.addEventListener("change", (e) => this._onChange(e));
      root.addEventListener("input", (e) => this._onInput(e));
      root.addEventListener("submit", (e) => this._onSubmit(e));
      root.addEventListener("keydown", (e) => {
        if (e.key === "Escape" && this._renaming) this._stopRenaming();
      });
      this._dialogEl.addEventListener("close", () => {
        if (!this._dialogEl.open) this._dialog = null;
      });
    }
    if (this._hass) {
      this._applyUrl();
      this._subscribe();
      this._load(); // catch up on anything missed while away
    }
    this._render();
  }

  disconnectedCallback() {
    this._unsub?.();
    this._unsub = null;
    this._conn?.removeEventListener("ready", this._onVisible);
    this._conn = null;
    document.removeEventListener("visibilitychange", this._onVisible);
    window.removeEventListener("focus", this._onVisible);
    window.removeEventListener("pageshow", this._onVisible);
    window.removeEventListener("popstate", this._onPop);
    window.removeEventListener("location-changed", this._onPop);
    clearInterval(this._pollTimer);
    clearTimeout(this._refreshTimer);
  }

  get _dialogEl() {
    return this.shadowRoot?.querySelector("dialog"); // none until the page is first shown
  }

  // Links and the browser's Back button: /homekeep-lists?list=<id> opens one list

  _applyUrl() {
    const id = new URLSearchParams(window.location.search).get("list");
    if (id === this._listId) return;
    this._listId = id;
    this._list = null;
    this._error = null;
    this._draft = "";
    this._renaming = null;
    this._historyShown = HISTORY_STEP;
    this._dialogEl?.close();
    this._render();
  }

  _go(listId, replace = false) {
    const url = listId ? `/homekeep-lists?list=${encodeURIComponent(listId)}` : "/homekeep-lists";
    window.history[replace ? "replaceState" : "pushState"](window.history.state, "", url);
    this._applyUrl();
    this._load();
    window.scrollTo(0, 0);
  }

  // Live updates from other phones, computers and voice assistants

  async _subscribe() {
    if (this._unsub || this._subscribing || !this._hass || !this.isConnected) return;
    this._subscribing = true;
    try {
      const unsub = await this._hass.connection.subscribeMessage(() => this._refreshSoon(), {
        type: "homekeep_lists/subscribe",
      });
      if (this.isConnected) {
        this._unsub = unsub;
        // Updates sent while the phone app was in the background are lost.
        this._conn = this._hass.connection;
        this._conn.addEventListener("ready", this._onVisible);
      } else {
        unsub();
      }
    } catch (err) {
      console.warn("homekeep-lists: live updates unavailable", err);
    }
    this._subscribing = false;
  }

  _refreshSoon() {
    clearTimeout(this._refreshTimer);
    this._refreshTimer = setTimeout(() => this._load(), 150);
  }

  _ws(command, args = {}) {
    return this._hass.callWS({ type: `homekeep_lists/${command}`, ...args });
  }

  async _load() {
    if (!this._hass) return;
    const listId = this._listId;
    const ticket = (this._ticket = (this._ticket || 0) + 1);
    let error = null;
    let result = null;
    try {
      result = await (listId ? this._ws("list/get", { list_id: listId }) : this._ws("lists"));
    } catch (err) {
      error = err;
    }
    if (result && listId) await this._signPrint(listId);
    if (ticket !== this._ticket) return; // a newer request is on its way
    if (result) {
      this._canEdit = result.can_edit;
      if (listId) this._list = result.list;
      else this._lists = result.lists;
      this._loadError = null;
    } else {
      this._loadError = error.message || String(error);
      if (error.code === "not_found") this._list = null;
    }
    this._render();
  }

  // The phone apps can't print, but open this link in the phone's browser. That isn't
  // signed in, so the link has to be signed. It's made ahead of time, because browsers
  // block new tabs that open later than the tap. Renewed well before it runs out.
  async _signPrint(listId) {
    const age = (Date.now() - this._print?.at) / 1000;
    if (this._print?.listId === listId && age < PRINT_LINK_LASTS / 2) return;
    try {
      const { path } = await this._hass.callWS({
        type: "auth/sign_path",
        path: `/api/homekeep_lists/print/${listId}`,
        expires: PRINT_LINK_LASTS,
      });
      this._print = { listId, url: this._hass.hassUrl(path), at: Date.now() };
    } catch (err) {
      console.warn("homekeep-lists: printing unavailable", err);
    }
  }

  // Make a change, then show the result. Returns false if it failed.
  async _change(command, args = {}, key = null) {
    if (key) this._busy.add(key);
    this._error = null;
    this._render();
    let ok = true;
    try {
      await this._ws(command, { list_id: this._listId, ...args });
    } catch (err) {
      ok = false;
      this._error = err.message || String(err);
    }
    await this._load();
    if (key) this._busy.delete(key);
    this._render();
    return ok;
  }

  // What people do

  _onClick(e) {
    if (e.target === this._dialogEl) {
      // Outside the dialog's edges, so on the backdrop.
      const box = this._dialogEl.getBoundingClientRect();
      const inside = e.clientX >= box.left && e.clientX <= box.right && e.clientY >= box.top && e.clientY <= box.bottom;
      if (!inside && !this._dialog?.saving) this._dialogEl.close();
      return;
    }
    const el = e.target.closest("[data-action]");
    if (!el || el.disabled) return;
    const { action, id } = el.dataset;
    if (action === "menu") {
      this.dispatchEvent(new Event("hass-toggle-menu", { bubbles: true, composed: true }));
    } else if (action === "back") this._go(null);
    else if (action === "open") this._go(id);
    else if (action === "new") this._openDialog({ kind: "new", name: "", icon: DEFAULT_ICON });
    else if (action === "edit") this._openDialog({ kind: "edit", name: this._list.name, icon: this._list.icon });
    else if (action === "remove") this._change("item/remove", { uid: id }, id);
    else if (action === "rename") {
      this._renaming = { uid: id, name: this._list.items.find((i) => i.uid === id).name };
      this._render();
      this.shadowRoot.querySelector("[data-key=rename]")?.select();
    } else if (action === "again") this._change("item/add", { name: el.dataset.name }, id);
    else if (action === "forget") this._change("history/delete", { history_id: id }, id);
    else if (action === "more") {
      this._historyShown += HISTORY_STEP;
      this._render();
    } else if (action === "clear") this._openDialog({ kind: "clear" });
    else if (action === "ask-delete") this._openDialog({ kind: "delete" });
    else if (action === "cancel") this._dialogEl.close();
    else if (action === "confirm-clear") {
      this._dialogEl.close();
      this._change("history/clear");
    } else if (action === "confirm-delete") this._deleteList();
    else if (action === "icon") {
      this._dialog.icon = el.dataset.icon;
      this._showIcon(true);
    }
  }

  _onChange(e) {
    const uid = e.target.dataset.check;
    if (uid) this._change("item/complete", { uid }, uid);
  }

  _onInput(e) {
    const key = e.target.dataset.key;
    if (key === "add") this._draft = e.target.value;
    else if (key === "rename") this._renaming.name = e.target.value;
    else if (key === "name") this._dialog.name = e.target.value;
    else if (key === "icon") {
      this._dialog.icon = e.target.value.trim();
      this._showIcon(false);
    }
  }

  async _onSubmit(e) {
    e.preventDefault();
    const form = e.target.dataset.form;
    if (form === "add") {
      const name = this._draft.trim();
      if (!name) return;
      this._draft = "";
      if (!(await this._change("item/add", { name })) && !this._draft) {
        this._draft = name; // so it can be fixed instead of typed again
        this._render();
      }
    } else if (form === "rename") {
      const { uid, name } = this._renaming;
      const old = this._list.items.find((i) => i.uid === uid);
      if (!name.trim() || !old || name.trim() === old.name) return this._stopRenaming();
      if (await this._change("item/rename", { uid, name })) this._stopRenaming();
    } else if (form === "list") this._saveList();
  }

  _stopRenaming() {
    const uid = this._renaming?.uid;
    this._renaming = null;
    this._render();
    this.shadowRoot.querySelector(`[data-key="item-${uid}"]`)?.focus();
  }

  async _saveList() {
    const d = this._dialog;
    if (!d || d.saving) return;
    d.saving = true;
    d.error = null;
    this._renderDialog();
    try {
      // An empty icon goes back to the default one.
      const args = { name: d.name, icon: d.icon };
      if (d.kind === "new") {
        const { list } = await this._ws("list/create", args);
        this._dialogEl.close();
        this._go(list.id);
      } else {
        await this._ws("list/update", { list_id: this._listId, ...args });
        this._dialogEl.close();
        await this._load();
      }
    } catch (err) {
      d.saving = false;
      d.error = err.message || String(err);
      if (this._dialog === d) this._renderDialog();
    }
  }

  async _deleteList() {
    const id = this._listId;
    this._dialogEl.close();
    try {
      await this._ws("list/delete", { list_id: id });
      this._go(null, true); // Back shouldn't lead to a list that's gone
    } catch (err) {
      this._error = err.message || String(err);
      this._render();
    }
  }

  // Drawing

  _render() {
    const page = this.shadowRoot?.getElementById("page");
    if (!page) return;
    const error = this._error || this._loadError;
    const html = `${this._header()}<main>
      ${error ? `<div class="card error" role="alert">${esc(error)}</div>` : ""}
      ${this._listId ? this._listPage() : this._allLists()}</main>`;
    // Redrawing replaces every element, and a tap that's under way would be lost,
    // so only do it when something changed.
    if (html !== this._html) {
      this._html = html;
      const active = this.shadowRoot.activeElement;
      const key = active?.dataset.key;
      const cursor = active?.type === "text" ? [active.selectionStart, active.selectionEnd] : null;
      page.innerHTML = html;
      if (key && !this._dialogEl.open) {
        const el = page.querySelector(`[data-key="${key}"]`);
        el?.focus({ preventScroll: true });
        if (el && cursor) el.setSelectionRange(...cursor);
      }
    }
    // Typing changes the box but not the HTML, so clear it after adding an item.
    const add = page.querySelector("[data-key=add]");
    if (add && add.value !== this._draft) add.value = this._draft;
  }

  _header() {
    const left = this._listId
      ? `<button data-action="back" data-key="back" aria-label="All lists">${svg(ICON_BACK)}</button>`
      : this._narrow
        ? `<button data-action="menu" data-key="menu" aria-label="Menu">${svg(ICON_MENU)}</button>`
        : "";
    const print =
      this._list && this._print?.listId === this._listId
        ? `<a ${browserLink(this._print.url)} data-key="print" aria-label="Print list" title="Print list">${svg(ICON_PRINT)}</a>`
        : "";
    const edit =
      this._list && this._canEdit
        ? `<button data-action="edit" data-key="edit" aria-label="Edit list" title="Edit list">${svg(ICON_EDIT)}</button>`
        : "";
    return `<header>${left}<h1>${esc(this._listId ? this._list?.name || "" : "Lists")}</h1>${print}${edit}</header>`;
  }

  _allLists() {
    if (!this._lists) return "";
    const add = `<button class="btn primary" data-action="new" data-key="new">${svg(ICON_PLUS)}New list</button>`;
    if (!this._lists.length) {
      return `<div class="none"><p>No lists yet.</p>${this._canEdit ? add : ""}</div>`;
    }
    const tiles = this._lists.map(
      (l) => `<button class="tile" data-action="open" data-id="${esc(l.id)}" data-key="list-${esc(l.id)}">
        <ha-icon icon="${esc(l.icon)}"></ha-icon><span class="name">${esc(l.name)}</span>
        <span class="sub">${l.count === 1 ? "1 item" : l.count ? `${l.count} items` : "Empty"}</span></button>`
    );
    return `${this._canEdit ? `<div class="toolbar">${add}</div>` : ""}<div class="grid">${tiles.join("")}</div>`;
  }

  _listPage() {
    if (!this._list) return "";
    return `<div class="columns"><section><h2>On the list</h2><div class="card">${this._items()}</div></section>
      <section><h2>History</h2><div class="card">${this._history()}</div></section></div>`;
  }

  _items() {
    const add = this._canEdit
      ? `<form class="line" data-form="add"><input type="text" data-key="add" value="${esc(this._draft)}" maxlength="200"
          placeholder="Add an item" aria-label="Add an item" autocomplete="off" enterkeyhint="done">
          <button class="btn primary">Add</button></form>`
      : "";
    const rows = this._list.items.map((item) => this._itemRow(item));
    return add + (rows.join("") || `<div class="row"><div class="empty">Nothing on this list.</div></div>`);
  }

  _itemRow(item) {
    const id = esc(item.uid);
    const name = esc(item.name);
    if (!this._canEdit) return `<div class="row"><div class="main pad"><span>${name}</span></div></div>`;
    if (this._renaming?.uid === item.uid) {
      return `<div class="row"><form class="line" data-form="rename"><input type="text" data-key="rename" maxlength="200"
        value="${esc(this._renaming.name)}" aria-label="Item name" autocomplete="off" enterkeyhint="done">
        <button class="btn primary">Save</button></form></div>`;
    }
    const busy = this._busy.has(item.uid);
    return `<div class="row ${busy ? "busy" : ""}">
      <label class="box"><input type="checkbox" data-check="${id}" data-key="check-${id}" aria-label="Check off ${name}"
        ${busy ? "checked disabled" : ""}></label>
      <button class="main" data-action="rename" data-id="${id}" data-key="item-${id}" title="Rename"><span>${name}</span></button>
      <button class="del" data-action="remove" data-id="${id}" data-key="remove-${id}" aria-label="Remove ${name}"
        title="Remove" ${busy ? "disabled" : ""}>${svg(ICON_DELETE)}</button></div>`;
  }

  _history() {
    const all = this._list.history;
    if (!all.length) return `<div class="empty">Items you check off or remove show up here.</div>`;
    const rows = all.slice(0, this._historyShown).map((h) => {
      const id = esc(h.id);
      const name = esc(h.name);
      const times = h.count > 1 ? ` · ${h.count} times` : "";
      const text = `<span>${name}<span class="sub">${h.action === "completed" ? "Checked off" : "Removed"} ${this._when(h.at)}${times}</span></span>`;
      if (!this._canEdit) return `<div class="row"><div class="main pad">${text}</div></div>`;
      const listed = this._list.items.some((i) => sameName(i.name, h.name));
      const again = listed
        ? `<div class="main pad" title="On the list">${svg(ICON_CHECK)}${text}</div>`
        : `<button class="main pad" data-action="again" data-id="${id}" data-name="${name}" data-key="again-${id}"
            aria-label="Add ${name} to the list" title="Add to the list">${svg(ICON_PLUS)}${text}</button>`;
      return `<div class="row ${this._busy.has(h.id) ? "busy" : ""}">${again}
        <button class="del" data-action="forget" data-id="${id}" data-key="forget-${id}" aria-label="Delete ${name} from history"
          title="Delete from history">${svg(ICON_DELETE)}</button></div>`;
    });
    const more =
      all.length > this._historyShown
        ? `<div class="more"><button class="btn" data-action="more" data-key="more">Show more</button></div>`
        : "";
    const clear = this._canEdit
      ? `<div class="more"><button class="btn" data-action="clear" data-key="clear">Clear history</button></div>`
      : "";
    return rows.join("") + more + clear;
  }

  _when(iso) {
    const then = new Date(iso);
    const day = (d) => new Date(d.getFullYear(), d.getMonth(), d.getDate()).getTime();
    const days = Math.round((day(new Date()) - day(then)) / 86400000);
    if (days <= 0) return "today";
    if (days === 1) return "yesterday";
    const options = { month: "short", day: "numeric" };
    if (then.getFullYear() !== new Date().getFullYear()) options.year = "numeric";
    return then.toLocaleDateString(this._hass?.locale?.language, options);
  }

  // Dialogs

  _openDialog(dialog) {
    this._dialog = dialog;
    this._renderDialog();
    if (!this._dialogEl.open) this._dialogEl.showModal();
    this._dialogEl.querySelector("[autofocus]")?.focus();
  }

  _renderDialog() {
    const d = this._dialog;
    const cancel = `<button type="button" class="btn" data-action="cancel" ${d.saving ? "disabled" : ""}>Cancel</button>`;
    if (d.kind === "delete" || d.kind === "clear") {
      const deleting = d.kind === "delete";
      this._dialogEl.innerHTML = `
        <h3 id="dlg-title">${deleting ? `Delete ${esc(this._list.name)}?` : "Clear this list's history?"}</h3>
        <p>${deleting ? "Its items and history are deleted for everyone. You can't undo this." : "What's on the list now stays. You can't undo this."}</p>
        <div class="actions"><span class="spacer"></span>
          <button type="button" class="btn" data-action="cancel" autofocus>Cancel</button>
          <button type="button" class="btn danger-fill" data-action="confirm-${d.kind}">${deleting ? "Delete" : "Clear"}</button></div>`;
      return;
    }
    const icons = ICONS.map(
      ([icon, label]) => `<button type="button" data-action="icon" data-icon="mdi:${icon}" aria-label="${label}" title="${label}"
        aria-pressed="${d.icon === `mdi:${icon}`}"><ha-icon icon="mdi:${icon}"></ha-icon></button>`
    );
    this._dialogEl.innerHTML = `<form data-form="list">
      <h3 id="dlg-title">${d.kind === "new" ? "New list" : "Edit list"}</h3>
      ${d.error ? `<div class="error" role="alert">${esc(d.error)}</div>` : ""}
      <label>Name<input type="text" data-key="name" value="${esc(d.name)}" maxlength="60" required autocomplete="off"
        ${d.kind === "new" ? "autofocus" : ""}></label>
      <div class="icons" role="group" aria-label="Icon">${icons.join("")}</div>
      <div class="iconline"><label>Or any icon from Home Assistant<input type="text" data-key="icon" value="${esc(d.icon)}"
        placeholder="mdi:cart" autocomplete="off" autocapitalize="off" spellcheck="false"></label>
        <ha-icon data-preview icon="${esc(d.icon || DEFAULT_ICON)}"></ha-icon></div>
      <div class="actions">
        ${d.kind === "edit" ? `<button type="button" class="btn danger" data-action="ask-delete" ${d.saving ? "disabled" : ""}>Delete list</button>` : ""}
        <span class="spacer"></span>${cancel}
        <button class="btn primary" ${d.saving ? "disabled" : ""}>${d.kind === "new" ? "Create" : "Save"}</button></div></form>`;
  }

  // Update the icon choice in place, so typing isn't interrupted.
  _showIcon(updateText) {
    const { icon } = this._dialog;
    const dlg = this._dialogEl;
    for (const b of dlg.querySelectorAll("[data-icon]")) b.setAttribute("aria-pressed", b.dataset.icon === icon);
    if (updateText) dlg.querySelector("[data-key=icon]").value = icon;
    dlg.querySelector("[data-preview]").setAttribute("icon", /^[\w-]+:[\w-]+$/.test(icon) ? icon : DEFAULT_ICON);
  }
}

customElements.define("homekeep-lists-panel", HomekeepListsPanel);
