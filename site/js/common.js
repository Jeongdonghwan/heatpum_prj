// 공통 화면 효과: 스플래시, 헤더, 스크롤 등장(.reveal), 숫자 카운트, 히어로 슬라이드, 탭, 더보기, 모바일 메뉴
(() => {
  const root = document.documentElement;
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;

  const countUp = (el, from = 0, dur = 1300) => {
    const to = Number(el.dataset.count);
    const dec = (el.dataset.count.split('.')[1] || '').length;
    const fmt = (n) => n.toLocaleString('ko-KR', { minimumFractionDigits: dec, maximumFractionDigits: dec });
    if (reduce) { el.textContent = fmt(to); return; }
    const t0 = performance.now();
    const step = (t) => {
      const k = Math.min(1, (t - t0) / dur);
      el.textContent = fmt(from + (to - from) * (1 - Math.pow(1 - k, 3)));
      if (k < 1) requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  };

  // 스플래시: 냉매 사이클이 그려지며 12℃ → 70℃, 로고 → 사라짐
  const sp = document.querySelector('.splash');
  if (sp && !reduce) {
    const t = sp.querySelector('[data-count]');
    setTimeout(() => countUp(t, 12, 1300), 250);
    setTimeout(() => root.classList.add('splash-out'), 2300);
    setTimeout(() => { sp.remove(); root.classList.add('ready'); }, 3000);
  } else {
    sp && sp.remove();
    root.classList.add('ready');
  }

  // 헤더: 스크롤 내리면 흰 배경
  const onScroll = () => root.classList.toggle('scrolled', scrollY > 30);
  onScroll();
  addEventListener('scroll', onScroll, { passive: true });

  // 모바일 메뉴
  const burger = document.querySelector('.burger');
  burger && burger.addEventListener('click', () => {
    const open = root.classList.toggle('menu-open');
    burger.setAttribute('aria-expanded', String(open));
  });
  document.querySelectorAll('.gnb a').forEach((a) => a.addEventListener('click', () => root.classList.remove('menu-open')));

  // 스크롤 등장 + 카운트
  const io = new IntersectionObserver((es) => es.forEach((e) => {
    if (!e.isIntersecting) return;
    e.target.classList.add('in');
    e.target.querySelectorAll('[data-count]').forEach((c) => countUp(c));
    io.unobserve(e.target);
  }), { rootMargin: '0px 0px -8% 0px', threshold: 0.12 });
  document.querySelectorAll('.reveal').forEach((el) => (reduce ? el.classList.add('in') : io.observe(el)));

  // 히어로 사진 슬라이드 (6초)
  const slides = document.querySelectorAll('.hero-slides > *');
  const dots = document.querySelectorAll('.hero-dots button');
  let cur = 0, timer;
  const go = (i) => {
    slides[cur].classList.remove('on'); dots[cur] && dots[cur].setAttribute('aria-current', 'false');
    cur = (i + slides.length) % slides.length;
    slides[cur].classList.add('on'); dots[cur] && dots[cur].setAttribute('aria-current', 'true');
  };
  const play = () => { clearInterval(timer); if (!reduce && slides.length > 1) timer = setInterval(() => go(cur + 1), 6000); };
  dots.forEach((d, i) => d.addEventListener('click', () => { go(i); play(); }));
  play();

  // 탭
  document.querySelectorAll('[data-tabs]').forEach((box) => {
    const btns = box.querySelectorAll('[role=tab]');
    btns.forEach((b) => b.addEventListener('click', () => {
      btns.forEach((x) => { x.setAttribute('aria-selected', String(x === b)); document.getElementById(x.getAttribute('aria-controls')).hidden = x !== b; });
    }));
  });

  // 더보기
  document.querySelectorAll('[data-more]').forEach((btn) => btn.addEventListener('click', () => {
    document.getElementById(btn.dataset.more).classList.add('all');
    btn.remove();
  }));
})();
