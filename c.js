/* عداد زوار المواقع - شمس النيل. لا يخزّن أي بيانات شخصية: معرّف عشوائي في متصفح الزائر فقط. */
(function () {
  try {
    var cs = document.currentScript || document.querySelector('script[data-site]');
    var site = (cs && cs.getAttribute('data-site')) || location.hostname;
    if (/\.vercel\.app$/.test(location.hostname)) site += ' - فيرسل';
    var segs = location.pathname.split('/').filter(Boolean);
    if (/(^|\.)github\.io$/.test(location.hostname)) segs = segs.slice(1);
    var p = segs.join('/') || 'home';
    if (p.length > 80) p = p.slice(0, 80);
    var k = 'sc_vid', vid = null;
    try { vid = localStorage.getItem(k); } catch (e) {}
    if (!vid) {
      vid = 'v' + Math.random().toString(36).slice(2, 10) + Date.now().toString(36).slice(-4);
      try { localStorage.setItem(k, vid); } catch (e) {}
    }
    var u = 'https://script.google.com/macros/s/AKfycbzYRWcadjc--uyRs_y-MLgyt76FjiP2ybAujIY7PrevdhfnGZuoVhfV4-_f5jGc415X/exec'
      + '?s=' + encodeURIComponent(site) + '&p=' + encodeURIComponent(p) + '&v=' + encodeURIComponent(vid);
    setTimeout(function () { try { var i = new Image(); i.src = u; } catch (e) {} }, 1500);
  } catch (e) {}
})();
