/* FP.device: is this a phone or a desktop browser?
   Runs in <head> so the page never flashes the wrong layout.

   Sets on <html>:
     data-device="phone" | "desktop"   layout density
     data-input="touch"  | "pointer"   how they'll interact (swipe vs hover and arrows)

   Use from other scripts:
     FP.device.get()        -> { kind, input, narrow, hint }
     FP.device.isPhone()    -> true / false
     FP.device.on(fn)       -> calls fn(state) now and whenever it changes; returns an unsubscribe function

   It combines three signals and never relies on the user-agent string:
     1. viewport width (the same 640 px breakpoint the CSS uses)
     2. pointer and hover media queries (finger or mouse)
     3. the User-Agent Client Hint navigator.userAgentData.mobile, where the browser offers it
   Plain responsive CSS still works on its own; these attributes only fine-tune it. */
(function () {
  var FP = window.FP = window.FP || {};
  var mm = window.matchMedia ? function (q) { return window.matchMedia(q); } : function () { return { matches: false }; };
  var qNarrow = mm('(max-width: 640px)'), qCoarse = mm('(pointer: coarse)'), qHover = mm('(hover: hover)');
  var subs = [];

  function read() {
    var uad = navigator.userAgentData;
    var hint = uad && typeof uad.mobile === 'boolean' ? uad.mobile : null;
    var touch = qCoarse.matches && !qHover.matches;
    var narrow = qNarrow.matches;
    var shortSide = Math.min(screen.width || 9999, screen.height || 9999);
    // A phone is a narrow window, or a touch-only screen that is phone sized, unless the browser says it isn't mobile.
    var phone = narrow || (touch && hint !== false && shortSide < 600) || hint === true && touch;
    return { kind: phone ? 'phone' : 'desktop', input: touch ? 'touch' : 'pointer', narrow: narrow, hint: hint };
  }

  var cur = read();
  function apply() {
    var d = document.documentElement;
    d.setAttribute('data-device', cur.kind);
    d.setAttribute('data-input', cur.input);
  }
  function update() {
    var n = read();
    if (n.kind === cur.kind && n.input === cur.input && n.narrow === cur.narrow) return;
    cur = n; apply();
    subs.slice().forEach(function (fn) { try { fn(cur); } catch (e) { /* one bad listener shouldn't stop the rest */ } });
  }
  [qNarrow, qCoarse, qHover].forEach(function (q) {
    if (q.addEventListener) q.addEventListener('change', update);
    else if (q.addListener) q.addListener(update);
  });
  apply();

  FP.device = {
    get: function () { return cur; },
    isPhone: function () { return cur.kind === 'phone'; },
    isTouch: function () { return cur.input === 'touch'; },
    on: function (fn) {
      subs.push(fn); fn(cur);
      return function () { subs = subs.filter(function (f) { return f !== fn; }); };
    }
  };
})();
