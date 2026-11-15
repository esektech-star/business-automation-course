// תפריט נגישות של Atlas – נבנה בתוך האתר, בלי שירות חיצוני.
// ההגדרות נשמרות בדפדפן של הגולש וחלות על כל דפי האתר.
(function () {
  var STORAGE_KEY = 'atlas-a11y';
  var FONT_STEPS = [100, 115, 130, 150];
  var root = document.documentElement;

  var TOGGLES = [
    { key: 'contrast', cls: 'a11y-contrast', label: 'ניגודיות גבוהה' },
    { key: 'links', cls: 'a11y-links', label: 'הדגשת קישורים' },
    { key: 'font', cls: 'a11y-font', label: 'גופן קריא' },
    { key: 'spacing', cls: 'a11y-spacing', label: 'ריווח טקסט' },
    { key: 'noanim', cls: 'a11y-noanim', label: 'עצירת אנימציות' }
  ];

  var state = load();
  apply();

  function load() {
    try {
      var saved = JSON.parse(localStorage.getItem(STORAGE_KEY));
      if (saved && typeof saved === 'object') return saved;
    } catch (e) { /* אחסון חסום – ממשיכים עם ברירת מחדל */ }
    return { fontStep: 0 };
  }

  function save() {
    try { localStorage.setItem(STORAGE_KEY, JSON.stringify(state)); } catch (e) { /* אין אחסון */ }
  }

  function apply() {
    var step = Math.max(0, Math.min(FONT_STEPS.length - 1, state.fontStep || 0));
    state.fontStep = step;
    root.style.fontSize = step ? FONT_STEPS[step] + '%' : '';
    TOGGLES.forEach(function (t) { root.classList.toggle(t.cls, !!state[t.key]); });
  }

  function build() {
    var wrap = document.createElement('div');
    wrap.className = 'a11y-widget';
    wrap.innerHTML =
      '<button type="button" class="a11y-toggle" aria-expanded="false" aria-controls="a11y-panel">' +
        '<svg aria-hidden="true" viewBox="0 0 24 24" fill="currentColor"><circle cx="12" cy="4" r="2"/><path d="M19 8.5c0 .6-.4 1-1 1.1l-4 .6V14l2 6.6a1 1 0 0 1-1.9.6L12 15.5l-2.1 5.7a1 1 0 0 1-1.9-.6l2-6.6v-3.8l-4-.6a1.1 1.1 0 0 1 .3-2.2C8.2 7.6 10 8 12 8s3.8-.4 5.7-.6c.7-.1 1.3.4 1.3 1.1z"/></svg>' +
        '<span class="visually-hidden">תפריט נגישות</span>' +
      '</button>' +
      '<div class="a11y-panel" id="a11y-panel" role="region" aria-label="תפריט נגישות" hidden>' +
        '<div class="a11y-head">' +
          '<h2 class="a11y-title">תפריט נגישות</h2>' +
          '<button type="button" class="a11y-close"><span aria-hidden="true">×</span><span class="visually-hidden">סגירת תפריט הנגישות</span></button>' +
        '</div>' +
        '<div class="a11y-group" role="group" aria-labelledby="a11y-size-label">' +
          '<span class="a11y-group-label" id="a11y-size-label">גודל טקסט</span>' +
          '<div class="a11y-size">' +
            '<button type="button" class="a11y-btn" data-act="smaller">הקטנה</button>' +
            '<span class="a11y-size-value" aria-live="polite"></span>' +
            '<button type="button" class="a11y-btn" data-act="bigger">הגדלה</button>' +
          '</div>' +
        '</div>' +
        '<div class="a11y-list">' +
          TOGGLES.map(function (t) {
            return '<button type="button" class="a11y-btn a11y-opt" data-key="' + t.key + '" aria-pressed="false">' + t.label + '</button>';
          }).join('') +
        '</div>' +
        '<button type="button" class="a11y-btn a11y-reset" data-act="reset">איפוס הגדרות</button>' +
        '<a class="a11y-statement" href="accessibility.html">הצהרת נגישות</a>' +
      '</div>';
    document.body.appendChild(wrap);

    var toggle = wrap.querySelector('.a11y-toggle');
    var panel = wrap.querySelector('.a11y-panel');
    var sizeValue = wrap.querySelector('.a11y-size-value');

    function render() {
      sizeValue.textContent = FONT_STEPS[state.fontStep] + '%';
      wrap.querySelectorAll('.a11y-opt').forEach(function (b) {
        b.setAttribute('aria-pressed', state[b.getAttribute('data-key')] ? 'true' : 'false');
      });
    }

    function open() {
      panel.hidden = false;
      toggle.setAttribute('aria-expanded', 'true');
      panel.querySelector('.a11y-close').focus();
    }

    function close(returnFocus) {
      panel.hidden = true;
      toggle.setAttribute('aria-expanded', 'false');
      if (returnFocus) toggle.focus();
    }

    toggle.addEventListener('click', function () {
      if (panel.hidden) open(); else close(false);
    });
    wrap.querySelector('.a11y-close').addEventListener('click', function () { close(true); });

    wrap.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && !panel.hidden) { e.preventDefault(); close(true); }
    });
    document.addEventListener('click', function (e) {
      if (!panel.hidden && !wrap.contains(e.target)) close(false);
    });

    panel.addEventListener('click', function (e) {
      var btn = e.target.closest('button');
      if (!btn || btn.classList.contains('a11y-close')) return;
      var key = btn.getAttribute('data-key');
      var act = btn.getAttribute('data-act');
      if (key) state[key] = !state[key];
      if (act === 'bigger') state.fontStep = Math.min(FONT_STEPS.length - 1, state.fontStep + 1);
      if (act === 'smaller') state.fontStep = Math.max(0, state.fontStep - 1);
      if (act === 'reset') state = { fontStep: 0 };
      apply();
      save();
      render();
    });

    render();
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', build);
  else build();
})();
