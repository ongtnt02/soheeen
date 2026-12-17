/* ==============================================================
   상담·전환 행동 추적 (GA4 G-LNP979JDDR)  v=20261217
   페이지 마크업은 건드리지 않고, 문서 단위(위임)로 클릭·제출을 감지한다.
   - phone_click   tel: 전화 걸기 링크
   - sms_click     sms: 문자 보내기 링크
   - kakao_click   카카오톡 링크(있을 때만)
   - contact_click 이메일·상담 CTA 버튼
   - form_submit   문의·예약 폼 제출
   - outbound_click 외부 사이트로 나가는 링크
   - download_click 파일 다운로드 링크
   - scroll_90     페이지 90% 스크롤(세션당 1회)
   - cta_view      주요 CTA가 화면의 50% 이상 보인 순간(세션당 1회)
   한 번의 클릭은 한 이벤트만 보낸다(전화 버튼은 phone_click만).
   ============================================================== */
(function () {
  'use strict';
  if (window.__contactTrackLoaded) { return; }
  window.__contactTrackLoaded = true;

  var mem = {};
  var CTA_TEXT = /(상담|문의|예약|신청|연락|전화|카톡|카카오|이메일|메일|enquire|inquir|contact|reserve|booking|apply)/i;
  var CTA_HREF = /(contact|reserve|enquire|inquir|문의|상담)/i;

  function send(name, params) {
    var p = params || {};
    if (!p.page_path) { p.page_path = location.pathname + (location.search || ''); }
    try {
      (window.__ctEvents = window.__ctEvents || []).push({ name: name, params: p, at: new Date().toISOString() });
    } catch (e) {}
    try {
      if (typeof window.gtag === 'function') {
        window.gtag('event', name, p);
      } else {
        (window.dataLayer = window.dataLayer || []).push(['event', name, p]);
      }
    } catch (e2) {}
  }

  function once(key) {
    var k = 'ct_' + key + '_' + location.pathname;
    try {
      if (window.sessionStorage.getItem(k)) { return false; }
      window.sessionStorage.setItem(k, '1');
      return true;
    } catch (e) {
      if (mem[k]) { return false; }
      mem[k] = 1;
      return true;
    }
  }

  function sectionOf(el) {
    var generic = /^(section|sec|wrap|container|inner|content|page|main|body)$/i;
    var n = el;
    while (n && n.nodeType === 1 && n !== document.body) {
      if (n.id) { return n.id; }
      if (n.hasAttribute && n.hasAttribute('data-section')) { return n.getAttribute('data-section'); }
      if (n.tagName === 'SECTION') {
        var c = (n.className || '').toString().trim().split(/\s+/)[0];
        if (c && !generic.test(c)) { return c; }
        var h = n.querySelector('h1,h2,h3');
        var t = h ? (h.textContent || '').replace(/\s+/g, ' ').trim() : '';
        if (t) { return t.slice(0, 40); }
      }
      n = n.parentElement;
    }
    return 'body';
  }

  function textOf(el) {
    var t = el.getAttribute('aria-label') || el.innerText || el.textContent || '';
    return t.replace(/\s+/g, ' ').trim().slice(0, 100);
  }

  function digits(s) { return (s || '').replace(/[^0-9+]/g, ''); }

  function hostOf(url) {
    try { return new URL(url, location.href).host; } catch (e) { return ''; }
  }

  function isExternal(url) {
    try {
      var u = new URL(url, location.href);
      return /^https?:$/.test(u.protocol) && u.host !== location.host;
    } catch (e) { return false; }
  }

  function classOf(el) {
    var c = el.className;
    if (c && typeof c === 'object' && c.baseVal !== undefined) { return c.baseVal; }
    return (c || '').toString();
  }

  function isCta(el) {
    if (!el || el.nodeType !== 1) { return false; }
    if (el.hasAttribute('data-cta')) { return true; }
    if (/\b(btn|cta|contact-card|call-card|call-n|enq-tel|enq-form|header-cta)\b/i.test(classOf(el))) { return true; }
    var t = textOf(el);
    if (t && t.length <= 40 && CTA_TEXT.test(t) && !el.closest('header,footer,nav')) { return true; }
    return false;
  }

  function isContactCta(el, href) {
    if (el.hasAttribute('data-cta')) { return true; }
    var isBtn = /\b(btn|cta|button|contact-card|call-card|call-n|enq-tel|header-cta)\b/i.test(classOf(el));
    var t = textOf(el);
    if (t && t.length <= 40 && CTA_TEXT.test(t) && (isBtn || !el.closest('header,footer,nav'))) { return true; }
    if (isBtn && href && CTA_HREF.test(href)) { return true; }
    return false;
  }

  /* ---------- 클릭 ---------- */
  document.addEventListener('click', function (ev) {
    try {
      var el = ev.target;
      if (!el || !el.closest) { return; }
      var a = el.closest('a[href], area[href]');
      var other = el.closest('button, [data-cta]');
      var target = a || other;
      if (!target) { return; }

      var href = (a && a.getAttribute('href')) || target.getAttribute('data-href') || '';
      var low = href.toLowerCase();
      var params = { link_text: textOf(target), section: sectionOf(target) };

      if (/^tel:/.test(low)) {                       /* 전화 걸기 */
        params.phone_number = digits(href);
        send('phone_click', params);
        return;
      }
      if (/^sms:/.test(low)) {                       /* 문자 보내기 */
        params.phone_number = digits(href);
        send('sms_click', params);
        return;
      }
      if (/^kakaotalk:/.test(low) || (/^https?:/.test(low) && /(^|\.)kakao\.com/.test(hostOf(href)) && /(talk|open)/.test(low))) {
        params.link_url = href;                      /* 카카오톡 상담 */
        send('kakao_click', params);
        return;
      }
      if (/^mailto:/.test(low)) {                    /* 이메일 문의 */
        params.contact_type = 'email';
        params.link_url = href.split('?')[0];
        send('contact_click', params);
        return;
      }
      if (target.hasAttribute('download') || /\.(pdf|hwp|hwpx|docx?|xlsx?|pptx?|zip|7z|mp4|mov|ai|psd|csv)([?#]|$)/i.test(low)) {
        params.file_name = href.split(/[?#]/)[0].split('/').pop();
        send('download_click', params);
        return;
      }
      if (href && isExternal(href)) {                /* 외부 링크 */
        params.link_url = href;
        params.link_domain = hostOf(href);
        send('outbound_click', params);
        return;
      }
      if (href && !/^javascript:/i.test(low) && isContactCta(target, href)) {
        params.contact_type = href.charAt(0) === '#' ? 'anchor' : 'page';
        params.link_url = href;
        send('contact_click', params);
      }
    } catch (e) {}
  }, true);

  /* ---------- 폼 제출 ---------- */
  document.addEventListener('submit', function (ev) {
    try {
      var f = ev.target;
      if (!f || f.tagName !== 'FORM') { return; }
      send('form_submit', {
        form_id: f.id || f.getAttribute('name') || 'form',
        form_action: (f.getAttribute('action') || 'js').split('?')[0].slice(0, 80),
        section: sectionOf(f)
      });
    } catch (e) {}
  }, true);

  /* ---------- 90% 스크롤 (세션당 1회) ---------- */
  var scrollDone = false;
  function onScroll() {
    if (scrollDone) { return; }
    try {
      var d = document.documentElement;
      var h = Math.max(d.scrollHeight, document.body ? document.body.scrollHeight : 0);
      var vh = window.innerHeight || d.clientHeight || 0;
      var y = window.pageYOffset || d.scrollTop || 0;
      if (h - vh < 200) { return; }
      if (y / (h - vh) >= 0.9) {
        scrollDone = true;
        if (once('scroll90')) { send('scroll_90', { percent: 90 }); }
      }
    } catch (e) {}
  }
  window.addEventListener('scroll', onScroll, { passive: true });
  window.addEventListener('resize', onScroll);

  /* ---------- CTA 노출 (50% 이상, 세션당 1회) ---------- */
  function watchCtas() {
    if (!('IntersectionObserver' in window)) { return; }
    var nodes = document.querySelectorAll('[data-cta], a.btn, .btn, [class*="cta"], .hero-actions a, .contact-card, .call-card, .enq-form');
    var list = [];
    for (var i = 0; i < nodes.length; i++) {
      if (isCta(nodes[i])) { nodes[i].__ctIdx = list.length; list.push(nodes[i]); }
    }
    if (!list.length) { return; }
    var io = new IntersectionObserver(function (entries) {
      for (var j = 0; j < entries.length; j++) {
        var en = entries[j];
        if (!en.isIntersecting || en.intersectionRatio < 0.5) { continue; }
        var el = en.target;
        var key = el.id || ('cta' + el.__ctIdx);
        io.unobserve(el);
        if (!once('ctaview_' + key)) { continue; }
        send('cta_view', { cta_id: key, cta_text: textOf(el), section: sectionOf(el) });
      }
    }, { threshold: [0.5] });
    for (var k = 0; k < list.length; k++) { io.observe(list[k]); }
  }

  function init() {
    try { onScroll(); } catch (e) {}
    try { watchCtas(); } catch (e) {}
  }
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
