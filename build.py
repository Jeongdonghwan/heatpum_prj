# 페이지 조립: src/<이름>.html(본문) + 공통 머리·헤더·푸터 → site/<이름>.html
# 실행: python build.py
from pathlib import Path

ROOT = Path(__file__).parent
SITE = "https://www.hwinstar.com"

# 이름: (title, description, 메뉴 표시 이름 / None, 서브 비주얼 문구, 서브 비주얼 사진)
PAGES = {
    "index":   ("㈜윈스타히트펌프 — 공기열 히트펌프 전문 제조",
                "충북 진천 ㈜윈스타히트펌프. 골프장 클럽하우스·사우나 급탕용 공기열 히트펌프 AHP 시리즈 제조, 설계·배관·온수탱크·통합관제까지 시공.", None, None, None),
    "company": ("회사소개 — ㈜윈스타히트펌프",
                "1992년 창업, 충북 진천 본사·공장. 공기열원 히트펌프 제조와 폐수열 냉난방 시공, 연혁과 인증.", "회사소개",
                "1992년부터 히트펌프를 만들어 온 진천의 제조사입니다.", "hq.webp"),
    "product": ("제품 — AHP 시리즈 공기열 히트펌프 | ㈜윈스타히트펌프",
                "AHP-100H·150H·200H·300H 사양: 난방능력 33,200~106,240kcal/h, 급탕 1,000~3,000ℓ/h, 밀폐형 스크롤 이원 압축기.", "제품",
                "급탕·바닥난방·냉방을 한 대로. AHP 시리즈 네 가지 용량.", "hero-units-1440.webp"),
    "tech":    ("기술 — 케스케이드 사이클과 경제성 | ㈜윈스타히트펌프",
                "저단 R410a·고단 R134a 케스케이드 사이클로 70℃ 온수 생산. 호텔 적용 예시와 연료별 운전비 비교.", "기술",
                "바깥 공기의 열을 두 번 끌어올려 70℃ 온수를 만듭니다.", "daegu-hx.webp"),
    "cases":   ("시공사례 — 전국 골프장 클럽하우스 | ㈜윈스타히트펌프",
                "써닝포인트·썬밸리·남촌·히든밸리 등 전국 골프장 클럽하우스 히트펌프 설치 사례와 실측 절감률.", "시공사례",
                "2012년부터 전국 골프장 클럽하우스에 설치했습니다.", "ulsan-club-1440.webp"),
    "system":  ("통합관제 — 히트펌프 원격 감시·제어 | ㈜윈스타히트펌프",
                "RS-485 통신으로 실외기·온수탱크를 관제실 한 화면에서 감시하고 스케줄 운전·경보·기록을 관리합니다.", "통합관제",
                "관제실에서 실외기와 탱크를 한 화면으로 봅니다.", "scada-2.webp"),
    "contact": ("견적 문의 — ㈜윈스타히트펌프",
                "히트펌프 설치 상담·견적 문의. 전화 043-532-8895, 충북 진천군 문백면 도하3길 34.", "견적 문의",
                "지금 쓰는 연료와 연료비를 알려주시면 절감액을 계산해 드립니다.", "factory.webp"),
}
MENU = ["company", "product", "tech", "cases", "system"]

SPLASH = """<div class="splash" aria-hidden="true">
  <div class="splash-in">
    <svg viewBox="0 0 220 140" class="sp-cycle">
      <path class="sp-loop cold" d="M30 110 V40 Q30 30 40 30 H110"/>
      <path class="sp-loop hot" d="M110 30 H180 Q190 30 190 40 V100 Q190 110 180 110 H40 Q30 110 30 100"/>
      <circle cx="30" cy="70" r="7"/><circle cx="110" cy="30" r="7"/><circle cx="190" cy="70" r="7"/><circle cx="110" cy="110" r="7"/>
    </svg>
    <p class="sp-temp"><span data-count="70">12</span>℃</p>
    <img class="sp-logo" src="img/logo.webp" width="434" height="86" alt="">
  </div>
</div>
"""


def page(name, title, desc, label, lead, bg, body):
    cur = ' aria-current="page"'
    nav = "".join(f'<a href="{m}.html"{cur if m == name else ""}>{PAGES[m][2]}</a>' for m in MENU)
    url = SITE + ("/" if name == "index" else f"/{name}.html")
    sub = "" if name == "index" else f"""<section class="sub-hero">
  <img src="img/{bg}" alt="" class="sub-bg">
  <div class="wrap"><p class="crumb"><a href="index.html">홈</a> › {label}</p><h1>{label}</h1><p class="lead">{lead}</p></div>
</section>
"""
    return f"""<!doctype html>
<html lang="ko"{' class="home"' if name == "index" else ""}>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="㈜윈스타히트펌프">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/img/og.jpg">
<link rel="icon" href="img/favicon.png">
<script>document.documentElement.classList.add('js')</script>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
<link rel="stylesheet" href="css/style.css">
</head>
<body>
{SPLASH if name == "index" else ""}
<div class="util"><div class="util-in"><span>㈜윈스타히트펌프 · 충북 진천</span><a href="mailto:brk2001@naver.com">brk2001@naver.com</a><a href="tel:043-532-8895">T. 043-532-8895</a></div></div>
<header class="hd">
  <div class="hd-in">
    <a class="logo" href="index.html"><img src="img/logo.webp" width="434" height="86" alt="Winstar Heat Pump ㈜윈스타히트펌프"></a>
    <nav class="gnb" aria-label="주요 메뉴">{nav}<a class="m-only" href="contact.html">견적 문의</a></nav>
    <a class="hd-btn" href="contact.html">견적 문의</a>
    <button class="burger" type="button" aria-label="메뉴" aria-expanded="false"><span></span><span></span><span></span></button>
  </div>
</header>

<main>
{sub}{body.strip()}
</main>

{'' if name == "contact" else '<a class="side-tab" href="contact.html">견적 문의</a>'}
<footer class="ft">
  <div class="wrap ft-in">
    <img src="img/logo-white.webp" width="434" height="86" alt="Winstar Heat Pump" loading="lazy">
    <div>
      <nav class="ft-nav" aria-label="하단 메뉴">{nav}<a href="contact.html">견적 문의</a></nav>
      <p>㈜윈스타히트펌프 · 대표 박주열 · 사업자등록번호 837-86-00726</p>
      <p>충청북도 진천군 문백면 도하3길 34 · T. 043-532-8895 · F. 043-532-8894 · brk2001@naver.com</p>
      <p class="copy">© ㈜윈스타히트펌프. All rights reserved.</p>
    </div>
  </div>
</footer>
<script src="js/common.js"></script>
</body>
</html>
"""


if __name__ == "__main__":
    for name, (title, desc, label, lead, bg) in PAGES.items():
        body = (ROOT / "src" / f"{name}.html").read_text(encoding="utf-8")
        (ROOT / "site" / f"{name}.html").write_text(page(name, title, desc, label, lead, bg, body), encoding="utf-8")
        print("site/" + name + ".html")
