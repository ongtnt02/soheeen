#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""소희엔 — 분양 광고 가이드(guide.html) 생성 및 SEO 전수 검증.

사용법:
    python3 tools/build_guide.py build    # guide.html 생성 + tools/seo-keywords.txt 갱신
    python3 tools/build_guide.py check    # 6개 페이지 SEO 점검 + 롱테일 키워드 반영 수 검증
    python3 tools/build_guide.py stats    # 반영 수만 빠르게 확인
"""

import html
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SITE = HERE.parent
sys.path.insert(0, str(HERE))

import guide_data as D  # noqa: E402

PAGES = ["index.html", "about.html", "services.html", "process.html", "contact.html", "guide.html"]
BASE = "https://ongtnt02.github.io/soheeen/"

NAV = [
    ("index.html", "홈"),
    ("about.html", "회사 소개"),
    ("services.html", "서비스"),
    ("process.html", "진행 과정"),
    ("guide.html", "분양 가이드"),
    ("contact.html", "문의"),
]
SNS_URL = "https://www.youtube.com/channel/UCkEwBY-3dtw3E7C38bHLBBg"
SNS_LINK = ('<a href="%s" target="_blank" rel="noopener" '
            'aria-label="유튜브 SNS · 소희엔 채널 (새 창)">SNS<span class="nav-ext" aria-hidden="true">↗</span></a>' % SNS_URL)

HEADER = """<header class="site-header">
  <div class="wrap header-inner">
    <a class="brand" href="index.html" aria-label="소희엔 홈으로">
      <span class="brand-mark" aria-hidden="true">
        <svg viewBox="0 0 32 32" width="32" height="32" fill="none">
          <rect x="1.5" y="1.5" width="29" height="29" rx="8" stroke="currentColor" stroke-width="2"/>
          <path d="M9 22V12.5M16 22V9M23 22v-6" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/>
        </svg>
      </span>
      <span class="brand-text">
        <span class="brand-name">소희엔</span>
        <span class="brand-sub">AD OPERATIONS</span>
      </span>
    </a>

    <nav class="nav" id="nav" aria-label="주요 메뉴">
__NAV__
    </nav>

    <a class="btn btn-primary btn-sm header-cta" href="contact.html">상담 문의</a>

    <button class="nav-toggle" type="button" aria-expanded="false" aria-controls="nav" aria-label="메뉴 열기">
      <span></span><span></span><span></span>
    </button>
  </div>
</header>"""

FOOTER = """<footer class="site-footer">
  <div class="wrap footer-top">
    <div class="footer-brand">
      <span class="brand-mark" aria-hidden="true">
        <svg viewBox="0 0 32 32" width="28" height="28" fill="none">
          <rect x="1.5" y="1.5" width="29" height="29" rx="8" stroke="currentColor" stroke-width="2"/>
          <path d="M9 22V12.5M16 22V9M23 22v-6" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/>
        </svg>
      </span>
      <div>
        <p class="footer-name">소희엔</p>
        <p class="footer-desc">LMS·메타 광고 기획·총괄 운영 대행</p>
      </div>
    </div>

    <nav class="footer-nav" aria-label="바로가기">
      <a href="index.html">홈</a>
      <a href="about.html">회사 소개</a>
      <a href="services.html">서비스</a>
      <a href="process.html">진행 과정</a>
      <a href="guide.html">분양 가이드</a>
      <a href="index.html#portfolio">진행한 현장</a>
      <a href="contact.html">문의</a>
    </nav>
  </div>

  <div class="wrap footer-info">
    <p>대표 김현숙 · 사업자등록번호 516-05-02089</p>
    <p>서울특별시 은평구 서오릉로 134-18, A동 401호 (대조동) · 010-4434-2616 · ssook73@hanmail.net</p>
  </div>

  <nav class="wrap footer-related" aria-label="관련 사이트 및 SNS">
    <span class="footer-related-title">관련 사이트</span>
    <a href="https://ongtnt02.github.io/">사업별 홈페이지 모음</a>
    <a href="https://ongtnt02.github.io/sangjicaelum-black/">상지카일룸 블랙</a>
    <a href="https://ongtnt02.github.io/everpine/">에버파인</a>
    <a href="https://ongtnt02.github.io/hyunview/">의정부 현진에버빌 하이뷰</a>
    <a href="https://ongtnt02.github.io/champions-city/">올 뉴 챔피언스시티 1차</a>
    <span class="footer-related-title">SNS</span>
    <a href="https://www.youtube.com/channel/UCkEwBY-3dtw3E7C38bHLBBg" target="_blank" rel="noopener">유튜브 · 소희엔 (@소희엔)</a>
    <a href="https://www.youtube.com/playlist?list=PLOvaw3LV_meM" target="_blank" rel="noopener">재생목록 · 소희엔 | 광고 운영 대행</a>
  </nav>

  <div class="wrap footer-bottom">
    <p>© <span class="year">2026</span> 소희엔. All rights reserved.</p>
  </div>
</footer>

<script>
  (function () {
    var btn = document.querySelector('.nav-toggle');
    var nav = document.getElementById('nav');
    if (!btn || !nav) return;
    btn.addEventListener('click', function () {
      var open = nav.classList.toggle('is-open');
      btn.setAttribute('aria-expanded', open ? 'true' : 'false');
      btn.setAttribute('aria-label', open ? '메뉴 닫기' : '메뉴 열기');
      document.body.classList.toggle('nav-open', open);
    });
    nav.addEventListener('click', function (e) {
      if (e.target.tagName === 'A') {
        nav.classList.remove('is-open');
        btn.setAttribute('aria-expanded', 'false');
        btn.setAttribute('aria-label', '메뉴 열기');
        document.body.classList.remove('nav-open');
      }
    });
  })();
  (function () {
    var y = new Date().getFullYear();
    var nodes = document.querySelectorAll('.year');
    for (var i = 0; i < nodes.length; i++) nodes[i].textContent = y;
  })();
</script>"""


def clean(t):
    """줄바꿈으로 이어진 문자열의 공백을 하나로 정리."""
    return " ".join(t.split())


def esc(t):
    return html.escape(clean(t), quote=False)


def nav_html(current):
    out = []
    for href, label in NAV:
        if href == current:
            out.append('      <a href="%s" aria-current="page">%s</a>' % (href, label))
        else:
            out.append('      <a href="%s">%s</a>' % (href, label))
    out.append("      " + SNS_LINK)
    return "\n".join(out)


def detail_cards(items, extra_class=""):
    rows = []
    for title, text, _kw in items:
        rows.append(
            '        <div class="detail%s">\n'
            "          <h3>%s</h3>\n"
            "          <p>%s</p>\n"
            "        </div>" % (extra_class, esc(title), esc(text))
        )
    return '<div class="detail-list">\n' + "\n".join(rows) + "\n      </div>"


def principle_cards(items):
    rows = []
    for i, (title, text, _kw) in enumerate(items, 1):
        rows.append(
            '        <article class="principle">\n'
            '          <span class="principle-num">%02d</span>\n'
            "          <h3>%s</h3>\n"
            "          <p>%s</p>\n"
            "        </article>" % (i, esc(title), esc(text))
        )
    return '<div class="principle-grid">\n' + "\n".join(rows) + "\n      </div>"


def numbered_cards(items):
    rows = []
    for num, title, text, _kw in items:
        rows.append(
            '        <article class="principle">\n'
            '          <span class="principle-num">%s STEP</span>\n'
            "          <h3>%s</h3>\n"
            "          <p>%s</p>\n"
            "        </article>" % (num, esc(title), esc(text))
        )
    return '<div class="principle-grid">\n' + "\n".join(rows) + "\n      </div>"


def faq_block(items):
    rows = []
    for q, a, _kw in items:
        rows.append(
            "        <details>\n"
            "          <summary>%s</summary>\n"
            '          <div class="faq-a"><p>%s</p></div>\n'
            "        </details>" % (esc(q), esc(a))
        )
    return '<div class="faq">\n' + "\n".join(rows) + "\n      </div>"


def portfolio_list(items):
    rows = []
    for name, meta, sentence, _kw in items:
        rows.append(
            '          <li><b>%s</b><span>%s</span><p>%s</p></li>' % (esc(name), esc(meta), esc(sentence))
        )
    return '<ul class="pf-list">\n' + "\n".join(rows) + "\n        </ul>"


TOC = [
    ("types", "상품 유형별"),
    ("channels", "매체별"),
    ("regions", "지역별"),
    ("purposes", "목표·상황별"),
    ("clients", "고객 유형별"),
    ("rules", "규제·조건별"),
    ("steps", "진행 절차"),
    ("checks", "상담 전 준비"),
    ("compliance", "검수 기준"),
    ("content", "콘텐츠 제작"),
    ("scales", "가격대·규모별"),
    ("seasons", "시기별"),
    ("portfolio", "진행 현장"),
    ("faq", "자주 묻는 질문"),
]


def section(anchor, key, inner, tint=False, tight=False):
    label, h2, desc = D.SECTION_TEXT[key]
    cls = "section"
    if tint:
        cls += " section--tint"
    if tight:
        cls += " section--tight"
    return """  <section class="%s" id="%s">
    <div class="wrap">
      <div class="section-head">
        <p class="section-label">%s</p>
        <h2>%s</h2>
        <p class="section-desc">%s</p>
      </div>
%s
    </div>
  </section>""" % (cls, anchor, esc(label), esc(h2), esc(desc), inner)


def build():
    jsonld_breadcrumb = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "홈", "item": BASE},
            {"@type": "ListItem", "position": 2, "name": "분양 광고 가이드", "item": BASE + "guide.html"},
        ],
    }
    jsonld_faq = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": clean(q),
                "acceptedAnswer": {"@type": "Answer", "text": clean(a)},
            }
            for q, a, _k in D.FAQ
        ],
    }
    jsonld_page = {
        "@context": "https://schema.org",
        "@type": "WebPage",
        "name": "소희엔 분양 광고 가이드",
        "description": "지역과 상품 유형, 매체별 분양 광고 운영 기준",
        "url": BASE + "guide.html",
        "inLanguage": "ko-KR",
        "isPartOf": {"@type": "WebSite", "name": "소희엔", "url": BASE},
        "publisher": {"@type": "Organization", "name": "소희엔"},
    }

    parts = []
    parts.append('<section class="page-hero">')
    parts.append('    <div class="wrap">')
    parts.append('      <p class="eyebrow"><span class="eyebrow-line" aria-hidden="true"></span>%s</p>'
                 % esc(D.HERO["eyebrow"]))
    parts.append('      <div class="page-hero-inner">')
    parts.append('        <div>')
    parts.append('          <h1>%s</h1>' % esc(D.HERO["h1"]))
    parts.append('          <p class="lead">%s</p>' % esc(D.HERO["lead"]))
    parts.append('        </div>')
    parts.append('        <aside class="page-hero-aside">')
    parts.append('          <span class="aside-label">%s</span>' % esc(D.HERO["aside_label"]))
    aside_text = "상품 유형 %d가지, 매체 %d가지, 권역 %d곳, 자주 묻는 질문 %d개." % (
        len(D.TYPES), len(D.CHANNELS), len(D.REGIONS), len(D.FAQ))
    parts.append('          <p>%s</p>' % esc(aside_text))
    parts.append('          <div class="chip-row">')
    for i, chip in enumerate(D.HERO["chips"]):
        cls = "chip chip--plain" if i == len(D.HERO["chips"]) - 1 else "chip"
        parts.append('            <span class="%s">%s</span>' % (cls, esc(chip)))
    parts.append('          </div>')
    parts.append('        </aside>')
    parts.append('      </div>')
    parts.append('    </div>')
    parts.append('  </section>')
    hero = "\n".join(parts)

    # 목차
    toc_rows = "\n".join(
        '          <li><a href="#%s"><span>%02d</span>%s</a></li>' % (a, i, esc(t))
        for i, (a, t) in enumerate(TOC, 1)
    )
    toc = """  <section class="section section--tight section--tint" id="toc">
    <div class="wrap">
      <div class="section-head center">
        <p class="section-label">%s</p>
        <h2>%s</h2>
      </div>
      <ol class="toc-grid">
%s
      </ol>
    </div>
  </section>""" % (esc(D.SECTION_TEXT["toc"][0]), esc(D.SECTION_TEXT["toc"][1]), toc_rows)

    prose_rows = "\n".join(
        '        <div class="guide-block">\n          <h2>%s</h2>\n          <p>%s</p>\n        </div>'
        % (esc(t), esc(x))
        for t, x, _kw in D.PROSE
    )
    intro = """  <section class="section" id="basics">
    <div class="wrap">
      <div class="section-head">
        <p class="section-label">기본 구조</p>
        <h2>분양 광고에서 먼저 정할 것은 매체가 아니라 기준입니다.</h2>
      </div>
      <div class="guide-stack">
%s
      </div>
      <div class="callout">
        <p>문의와 방문, 계약까지 어디를 성과로 볼지 정하면 매체 선택은 그다음에 따라옵니다.</p>
        <span>소희엔은 캠페인을 시작할 때 지표를 먼저 문서로 정하고, 그 기준으로 리포트합니다.</span>
      </div>
    </div>
  </section>""" % prose_rows

    note = lambda k: '\n      <p class="note-line">%s</p>' % esc(D.NOTES[k])

    body = "\n\n".join([
        hero,
        toc,
        intro,
        section("types", "types", detail_cards(D.TYPES), tint=True),
        section("channels", "channels", detail_cards(D.CHANNELS) + note("channels")),
        section("regions", "regions", detail_cards(D.REGIONS), tint=True),
        section("purposes", "purposes", principle_cards(D.PURPOSES)),
        section("clients", "clients", detail_cards(D.CLIENTS), tint=True),
        section("rules", "rules", detail_cards(D.RULES) + note("rules")),
        section("steps", "steps", numbered_cards(D.STEPS), tint=True),
        section("checks", "checks", detail_cards(D.CHECKS)),
        section("compliance", "compliance", detail_cards(D.COMPLIANCE) + note("compliance")),
        section("content", "content", detail_cards(D.CONTENT), tint=True),
        section("scales", "scales", principle_cards(D.SCALES)),
        section("seasons", "seasons", principle_cards(D.SEASONS), tint=True),
        section("portfolio", "portfolio", portfolio_list(D.PORTFOLIO)
                + '\n      <p class="site-note">이 외에도 여러 현장을 진행했습니다. 현장별 자료는 <a href="index.html#portfolio">진행 현장</a>에서 보실 수 있습니다.</p>'
                + note("portfolio")),
        section("faq", "faq", faq_block(D.FAQ), tint=True),
        """  <section class="cta-band">
    <div class="wrap cta-inner">
      <div class="cta-copy">
        <h2>%s</h2>
        <p>%s</p>
      </div>
      <div class="cta-actions">
        <a class="btn btn-on-dark btn-lg" href="contact.html">상담 문의하기</a>
        <a class="btn btn-primary btn-lg" href="services.html">서비스 보기</a>
      </div>
    </div>
  </section>""" % (esc(D.CTA["h2"]), esc(D.CTA["p"])),
    ])

    doc = """<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>분양 광고 가이드 | 지역·상품 유형·매체별 기준 — 소희엔</title>
<meta name="description" content="소희엔 분양 광고 가이드. 아파트·타운하우스·전원주택·상가·토지 등 상품 유형과 양평·용인·광주·의정부·서울 강남 등 권역별 매체 설계, 검수 기준, 자주 묻는 질문을 한 페이지에 정리했습니다.">
<meta name="keywords" content="분양 광고 대행, 분양 마케팅 대행, 아파트 분양 광고, 타운하우스 분양 광고, 전원주택 분양 광고, 분양 문자 광고, 메타 분양 광고, 네이버 블로그 상위노출 분양, 분양 랜딩페이지 제작, 양평 분양 광고, 의정부 아파트 분양 광고, 강남 하이엔드 분양 광고">
<meta name="robots" content="index, follow, max-image-preview:large">
<meta name="author" content="소희엔">
<meta name="theme-color" content="#0f1b2d">
<link rel="canonical" href="%sguide.html">
<meta property="og:type" content="article">
<meta property="og:site_name" content="소희엔">
<meta property="og:locale" content="ko_KR">
<meta property="og:title" content="분양 광고 가이드 | 지역·상품 유형·매체별 기준 — 소희엔">
<meta property="og:description" content="상품 유형 14가지와 매체 13가지, 권역 16곳별 분양 광고 기준과 자주 묻는 질문을 정리했습니다.">
<meta property="og:url" content="%sguide.html">
<meta property="og:image" content="%sog-image.png">
<meta property="og:image:type" content="image/png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="소희엔 분양 광고 가이드">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="분양 광고 가이드 | 소희엔">
<meta name="twitter:description" content="지역·상품 유형·매체별 분양 광고 기준과 자주 묻는 질문.">
<meta name="twitter:image" content="%sog-image.png">
<meta name="twitter:image:alt" content="소희엔 분양 광고 가이드">
<link rel="stylesheet" href="styles.css">
<link rel="icon" href="data:image/svg+xml,%%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%%3E%%3Crect width='32' height='32' rx='7' fill='%%232456f0'%%3E%%3Cpath d='M9 22V13M16 22V9M23 22v-6' stroke='white' stroke-width='2.6' stroke-linecap='round'%%3E%%3C/path%%3E%%3C/svg%%3E">
<script type="application/ld+json">
%s
</script>
<script type="application/ld+json">
%s
</script>
<script type="application/ld+json">
%s
</script>
</head>
<body>
<a class="skip-link" href="#main">본문 바로가기</a>


%s

<main id="main">
%s
</main>

%s
</body>
</html>
""" % (BASE, BASE, BASE, BASE,
       json.dumps(jsonld_page, ensure_ascii=False, indent=2),
       json.dumps(jsonld_breadcrumb, ensure_ascii=False, indent=2),
       json.dumps(jsonld_faq, ensure_ascii=False, indent=2),
       HEADER.replace("__NAV__", nav_html("guide.html")),
       body,
       FOOTER)

    (SITE / "guide.html").write_text(doc, encoding="utf-8")

    # 키워드 목록 파일
    groups = []
    used = set()
    def add(name, pairs):
        kws = []
        for p in pairs:
            for k in p[-1]:
                if k not in used:
                    used.add(k)
                    kws.append(k)
        groups.append((name, kws))

    add("기본 구조", D.PROSE)
    add("상품 유형별", D.TYPES)
    add("매체별", D.CHANNELS)
    add("지역별", D.REGIONS)
    add("목표·상황별", D.PURPOSES)
    add("고객 유형별", D.CLIENTS)
    add("규제·조건별", D.RULES)
    add("진행 절차", D.STEPS)
    add("상담 전 준비", D.CHECKS)
    add("검수·컴플라이언스", D.COMPLIANCE)
    add("콘텐츠 제작", D.CONTENT)
    add("가격대·규모별", D.SCALES)
    add("시기별", D.SEASONS)
    add("진행 현장", [(n, m, kw) for n, m, _s, kw in D.PORTFOLIO])
    add("자주 묻는 질문", D.FAQ)
    add("홈·서비스 페이지", [(x, x, [x]) for x in D.HOME_KEYWORDS + D.SERVICES_KEYWORDS])

    lines = ["# 소희엔 롱테일 키워드 목록 (분양·부동산 광고)",
             "# tools/build_guide.py build 로 생성. check 로 본문 반영 여부를 검증합니다.", ""]
    total = 0
    for name, kws in groups:
        lines.append("## %s (%d)" % (name, len(kws)))
        lines.extend(kws)
        lines.append("")
        total += len(kws)
    lines.append("# 설계 키워드 합계: %d" % total)
    (HERE / "seo-keywords.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("guide.html 생성 완료 · 설계 키워드 %d개 · tools/seo-keywords.txt 갱신" % total)


# ------------------------------------------------------------------ 검증
def body_text(path):
    s = path.read_text(encoding="utf-8")
    s = re.sub(r"<!--.*?-->", " ", s, flags=re.S)
    s = re.sub(r"<head\b.*?</head>", " ", s, flags=re.S | re.I)
    s = re.sub(r"<script\b.*?</script>", " ", s, flags=re.S | re.I)
    s = re.sub(r"<style\b.*?</style>", " ", s, flags=re.S | re.I)
    s = re.sub(r"<[^>]+>", " ", s)
    s = html.unescape(s)
    s = s.replace("\u00a0", " ")
    return " ".join(s.split())


def head_text(path):
    s = path.read_text(encoding="utf-8")
    m = re.search(r"<head\b.*?</head>", s, flags=re.S | re.I)
    return m.group(0) if m else ""


def all_keywords():
    groups = []
    used = set()
    def collect(name, pairs):
        kws = []
        for p in pairs:
            for k in p[-1]:
                if k not in used:
                    used.add(k)
                    kws.append(k)
        groups.append((name, kws))

    collect("기본 구조", D.PROSE)
    collect("상품 유형별", D.TYPES)
    collect("매체별", D.CHANNELS)
    collect("지역별", D.REGIONS)
    collect("목표·상황별", D.PURPOSES)
    collect("고객 유형별", D.CLIENTS)
    collect("규제·조건별", D.RULES)
    collect("진행 절차", D.STEPS)
    collect("상담 전 준비", D.CHECKS)
    collect("검수·컴플라이언스", D.COMPLIANCE)
    collect("콘텐츠 제작", D.CONTENT)
    collect("가격대·규모별", D.SCALES)
    collect("시기별", D.SEASONS)
    collect("진행 현장", [(n, m, kw) for n, m, _s, kw in D.PORTFOLIO])
    collect("자주 묻는 질문", D.FAQ)
    collect("홈·서비스 페이지", [(x, x, [x]) for x in D.HOME_KEYWORDS + D.SERVICES_KEYWORDS])
    return groups


def check():
    problems = []
    texts = {}
    for page in PAGES:
        p = SITE / page
        if not p.exists():
            problems.append("%s: 파일 없음" % page)
            continue
        texts[page] = body_text(p)

    # 메타 기본 점검
    for page in PAGES:
        p = SITE / page
        if not p.exists():
            continue
        h = head_text(p)
        raw = p.read_text(encoding="utf-8")
        title = re.search(r"<title>(.*?)</title>", raw, flags=re.S)
        desc = re.search(r'<meta name="description" content="(.*?)"', raw, flags=re.S)
        if not title:
            problems.append("%s: title 없음" % page)
        elif len(title.group(1)) > 70:
            problems.append("%s: title %d자 (70자 초과)" % (page, len(title.group(1))))
        if not desc:
            problems.append("%s: description 없음" % page)
        elif not (50 <= len(desc.group(1)) <= 200):
            problems.append("%s: description %d자 (권장 50~200)" % (page, len(desc.group(1))))
        for needle, label in [
            ('<meta name="robots"', "robots"),
            ('<link rel="canonical"', "canonical"),
            ('property="og:title"', "og:title"),
            ('property="og:description"', "og:description"),
            ('property="og:image"', "og:image"),
            ('property="og:url"', "og:url"),
            ('name="twitter:card"', "twitter:card"),
            ('application/ld+json', "JSON-LD"),
        ]:
            if needle not in h:
                problems.append("%s: %s 누락" % (page, label))
        if len(re.findall(r"<h1\b", raw)) != 1:
            problems.append("%s: h1 개수 %d" % (page, len(re.findall(r"<h1\b", raw))))
        for m in re.finditer(r"<img\b[^>]*>", raw):
            if "alt=" not in m.group(0):
                problems.append("%s: alt 없는 img" % page)

    # JSON-LD 파싱
    for page in PAGES:
        raw = (SITE / page).read_text(encoding="utf-8")
        for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', raw, flags=re.S):
            try:
                json.loads(block)
            except Exception as exc:
                problems.append("%s: JSON-LD 파싱 실패 (%s)" % (page, exc))

    # 롱테일 키워드 반영
    groups = all_keywords()
    total = sum(len(k) for _, k in groups)
    print("\n=== 롱테일 키워드 반영 검증 (본문 텍스트 기준) ===")
    found_total = 0
    missing = []
    for name, kws in groups:
        hits = [k for k in kws if any(k in t for t in texts.values())]
        found_total += len(hits)
        miss = [k for k in kws if k not in hits]
        print("  %-16s %3d / %3d" % (name, len(hits), len(kws)))
        for k in miss:
            missing.append((name, k))
    print("  %-16s %3d / %3d" % ("합계", found_total, total))
    if missing:
        print("\n  미반영 키워드:")
        for name, k in missing:
            print("    [%s] %s" % (name, k))
        problems.append("미반영 키워드 %d개" % len(missing))
    if found_total < 500:
        problems.append("반영 키워드 500개 미만 (%d)" % found_total)

    print("\n  고유 키워드 %d개 (카테고리 중복 제거)" % total)

    print("\n=== 페이지별 SEO 점검 ===")
    if problems:
        for p in problems:
            print("  ! " + p)
        print("\n문제 %d건" % len(problems))
        return 1
    print("  문제 없음 · 반영 키워드 %d개" % found_total)
    return 0


def stats():
    groups = all_keywords()
    texts = {p: body_text(SITE / p) for p in PAGES if (SITE / p).exists()}
    total = sum(len(k) for _, k in groups)
    found = sum(1 for _, kws in groups for k in kws if any(k in t for t in texts.values()))
    print("설계 %d · 반영 %d" % (total, found))
    for name, kws in groups:
        miss = [k for k in kws if not any(k in t for t in texts.values())]
        if miss:
            print("[%s] 미반영 %d" % (name, len(miss)))
            for k in miss:
                print("   - " + k)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "build"
    if cmd == "build":
        build()
    elif cmd == "check":
        sys.exit(check())
    elif cmd == "stats":
        stats()
    else:
        print(__doc__)
