// UI wiring: top bar, option/mode switches, lighting pill, preset bar, layers popover,
// drawers (blueprints/costs), help popover, FPS meter, loading bar, badges, toast,
// and the keyboard shortcuts (1/2 options · P presets · F walk · L lighting ·
// B blueprints · C costs · H hide UI · Esc close · ? help).
import { PRESET_DEFS } from './presets.js';

const $ = (sel) => document.querySelector(sel);
const $$ = (sel) => Array.from(document.querySelectorAll(sel));

let handlers = {};
let uiHidden = false;
let toastTimer = 0;

/**
 * Register all UI event handlers.
 * @param {{
 *   onOption:(k:'A'|'B')=>void, onMode:(m:'orbit'|'fp')=>void,
 *   onLighting:(k:'daylight'|'golden')=>void, onPreset:(id:string)=>void,
 *   onLayers:(s:{roofs:boolean,landscape:boolean,furniture:boolean,labels:boolean})=>void,
 *   onFpToggle:()=>void,
 * }} h
 */
export function init(h) {
  handlers = h;
  buildPresetBar();
  trackTopbarHeight();
  // The preset bar is visible at boot, so its toggle starts in the active state.
  $('#btn-presets').classList.toggle('active', !$('#presetbar').classList.contains('hidden'));
  syncDrawerButtons();

  $('#opt-A').addEventListener('click', () => handlers.onOption('A'));
  $('#opt-B').addEventListener('click', () => handlers.onOption('B'));
  $('#mode-orbit').addEventListener('click', () => handlers.onMode('orbit'));
  $('#mode-fp').addEventListener('click', () => handlers.onMode('fp'));
  $('#fp-exit').addEventListener('click', () => handlers.onMode('orbit'));

  $('#lighting-pill').addEventListener('click', () => {
    const pressed = $('#lighting-pill').getAttribute('aria-pressed') === 'true';
    handlers.onLighting(pressed ? 'daylight' : 'golden');
  });

  $('#btn-presets').addEventListener('click', () => togglePresetBar());
  $('#btn-layers').addEventListener('click', (e) => { e.stopPropagation(); togglePopover('#layers-pop'); });
  $('#btn-help').addEventListener('click', (e) => { e.stopPropagation(); togglePopover('#help-pop'); });
  $('#btn-fps').addEventListener('click', () => {
    const m = $('#fps-meter');
    m.hidden = !m.hidden;
    $('#btn-fps').classList.toggle('active', !m.hidden);
  });
  $('#btn-blueprints').addEventListener('click', () => toggleDrawer('blueprint-drawer'));
  $('#btn-costs').addEventListener('click', () => toggleDrawer('cost-drawer'));

  $$('.drawer-close').forEach((b) => b.addEventListener('click', () => closeDrawer(b.dataset.close)));

  for (const [id, key] of [['#layer-roofs', 'roofs'], ['#layer-landscape', 'landscape'], ['#layer-furniture', 'furniture'], ['#layer-labels', 'labels']]) {
    $(id).addEventListener('change', () => {
      handlers.onLayers({
        roofs: $('#layer-roofs').checked,
        landscape: $('#layer-landscape').checked,
        furniture: $('#layer-furniture').checked,
        labels: $('#layer-labels').checked,
      });
    });
  }

  // Click outside popovers closes them.
  document.addEventListener('click', (e) => {
    for (const pop of ['#layers-pop', '#help-pop']) {
      const el = $(pop);
      if (!el.hidden && !el.contains(e.target) && !e.target.closest(`#btn-${pop === '#layers-pop' ? 'layers' : 'help'}`)) {
        el.hidden = true;
      }
    }
  });

  document.addEventListener('keydown', onKeydown);
}

/** Expose the top bar's current height as --topbar-h so drawers hug its lower edge. */
function trackTopbarHeight() {
  const bar = $('#topbar');
  const apply = () => {
    document.documentElement.style.setProperty('--topbar-h', `${bar.offsetHeight}px`);
  };
  apply();
  if (typeof ResizeObserver === 'function') new ResizeObserver(apply).observe(bar);
  else window.addEventListener('resize', apply);
}

function onKeydown(e) {
  const tag = document.activeElement?.tagName;
  if (tag === 'INPUT' || tag === 'TEXTAREA' || e.ctrlKey || e.metaKey || e.altKey) return;
  // Holding a shortcut key auto-repeats keydown; toggles (presets/drawers/UI) must fire once per press.
  if (e.repeat) return;
  switch (e.key) {
    case '1': handlers.onOption('A'); break;
    case '2': handlers.onOption('B'); break;
    case 'p': case 'P': togglePresetBar(); break;
    case 'f': case 'F': handlers.onFpToggle(); break;
    case 'l': case 'L': {
      const pressed = $('#lighting-pill').getAttribute('aria-pressed') === 'true';
      handlers.onLighting(pressed ? 'daylight' : 'golden');
      break;
    }
    case 'b': case 'B': toggleDrawer('blueprint-drawer'); break;
    case 'c': case 'C': toggleDrawer('cost-drawer'); break;
    case 'h': case 'H': toggleUIHidden(); break;
    case '?': togglePopover('#help-pop'); break;
    case 'Escape':
      if (!$('#help-pop').hidden) $('#help-pop').hidden = true;
      else if (!$('#layers-pop').hidden) $('#layers-pop').hidden = true;
      else if (!$('#blueprint-drawer').hidden) closeDrawer('blueprint-drawer');
      else if (!$('#cost-drawer').hidden) closeDrawer('cost-drawer');
      // FP exit on Esc is handled by the controls manager (pointer lock / key).
      break;
    default: return;
  }
}

/** Populate the bottom preset bar from PRESET_DEFS. */
function buildPresetBar() {
  const bar = $('#presetbar');
  bar.innerHTML = '';
  for (const def of PRESET_DEFS) {
    const b = document.createElement('button');
    b.className = 'preset-btn';
    b.textContent = def.label;
    b.dataset.preset = def.id;
    b.title = `Camera preset: ${def.label}`;
    b.addEventListener('click', () => handlers.onPreset(def.id));
    bar.appendChild(b);
  }
}

export function setOptionActive(key) {
  $('#opt-A').classList.toggle('active', key === 'A');
  $('#opt-B').classList.toggle('active', key === 'B');
}

export function setModeActive(mode) {
  $('#mode-orbit').classList.toggle('active', mode === 'orbit');
  $('#mode-fp').classList.toggle('active', mode === 'fp');
  $('#fp-exit').hidden = mode !== 'fp';
}

export function setLightingActive(key) {
  const golden = key === 'golden';
  $('#lighting-pill').setAttribute('aria-pressed', String(golden));
  $('#lighting-toggle').classList.toggle('golden', golden);
}

export function setPresetActive(id) {
  $$('.preset-btn').forEach((b) => b.classList.toggle('active', b.dataset.preset === id));
}

export function setSubtitle(text) {
  $('#subtitle').textContent = text;
}

export function setFps(n) {
  $('#fps-meter').textContent = `${n} fps`;
}

/** @param {number|null} pct 0–100, or null for indeterminate @param {string} [text] */
export function setLoading(pct, text = 'Loading…') {
  const bar = $('#loadbar');
  if (pct === null && !text) { bar.hidden = true; return; }
  bar.hidden = false;
  $('#loadbar-fill').style.width = pct === null ? '100%' : `${pct}%`;
  $('#loadbar-text').textContent = pct === null ? text : `${text} · ${Math.round(pct)}%`;
}

export function setPlaceholderBadge(show) {
  $('#placeholder-badge').hidden = !show;
}

/** @param {string|null} text null hides the badge */
export function setModelBadge(text) {
  const el = $('#model-badge');
  el.hidden = !text;
  if (text) el.textContent = text;
}

export function toast(msg, ms = 3200) {
  const t = $('#toast');
  t.textContent = msg;
  t.hidden = false;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => { t.hidden = true; }, ms);
}

export function togglePresetBar() {
  $('#presetbar').classList.toggle('hidden');
  $('#btn-presets').classList.toggle('active', !$('#presetbar').classList.contains('hidden'));
}

export function toggleUIHidden() {
  uiHidden = !uiHidden;
  document.body.classList.toggle('ui-hidden', uiHidden);
  if (uiHidden) toast('UI hidden — press H to restore.', 2000);
}

function togglePopover(sel) {
  const el = $(sel);
  const willOpen = el.hidden;
  $('#layers-pop').hidden = true;
  $('#help-pop').hidden = true;
  el.hidden = !willOpen;
}

export function isDrawerOpen(id) {
  return !$(`#${id}`)?.hidden;
}

// Pending slide-out timers, keyed by drawer id. A non-zero timer means the drawer
// is closing: pressing its toggle again before 280 ms reopens it cleanly, and the
// timer of a closing drawer can never hide one that has been reopened.
const drawerTimers = {};

function syncDrawerButtons() {
  $('#btn-blueprints').classList.toggle('active', isDrawerOpen('blueprint-drawer'));
  $('#btn-costs').classList.toggle('active', isDrawerOpen('cost-drawer'));
}

export function toggleDrawer(id) {
  const el = $(`#${id}`);
  if (!el) return;
  if (el.hidden || drawerTimers[id]) openDrawer(id);
  else closeDrawer(id);
}

function openDrawer(id) {
  const el = $(`#${id}`);
  if (!el) return;
  // Only one drawer at a time: opening one immediately retracts the other.
  const other = id === 'blueprint-drawer' ? 'cost-drawer' : 'blueprint-drawer';
  closeDrawer(other);
  if (drawerTimers[id]) {
    clearTimeout(drawerTimers[id]);
    drawerTimers[id] = 0;
  }
  el.hidden = false;
  el.classList.remove('slide-out');
  void el.offsetWidth; // commit the off-screen pose so the slide-in transition runs
  el.classList.add('slide-out');
  // Drop the off-screen class on the next frame, with a wall-clock fallback so a
  // slow frame rate can never leave the drawer parked off-screen for a second+.
  const reveal = () => {
    if (!drawerTimers[id] && !el.hidden) el.classList.remove('slide-out');
  };
  requestAnimationFrame(() => requestAnimationFrame(reveal));
  setTimeout(reveal, 60);
  syncDrawerButtons();
  handlers.onDrawerOpen?.(id);
}

export function closeDrawer(id) {
  const el = $(`#${id}`);
  if (!el || el.hidden || drawerTimers[id]) return;
  el.classList.add('slide-out');
  drawerTimers[id] = setTimeout(() => {
    drawerTimers[id] = 0;
    el.hidden = true;
    el.classList.remove('slide-out');
    syncDrawerButtons();
  }, 280);
  syncDrawerButtons();
}

export function closeAllDrawers() {
  closeDrawer('blueprint-drawer');
  closeDrawer('cost-drawer');
}
