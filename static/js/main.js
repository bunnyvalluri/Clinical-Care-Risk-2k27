document.addEventListener('DOMContentLoaded', () => {
  // Sticky navbar scroll state + hide on scroll down / reveal on scroll up
  const nav = document.getElementById('mainNav');
  const mobileNav = document.querySelector('.mobile-bottom-nav');
  const primaryNavEl = document.getElementById('primaryNav');
  const moreSheetEl = document.getElementById('adminMoreSheet');
  if (nav || mobileNav) {
    let lastScrollY = window.scrollY;
    let ticking = false;
    const DELTA = 10;

    const updateNav = () => {
      const currentY = window.scrollY;
      if (nav) nav.classList.toggle('scrolled', currentY > 12);

      const menuOpen =
        (primaryNavEl && primaryNavEl.classList.contains('show')) ||
        (moreSheetEl && moreSheetEl.classList.contains('show')) ||
        document.querySelector('.modal.show');
      const focusInside =
        (nav && nav.contains(document.activeElement)) ||
        (mobileNav && mobileNav.contains(document.activeElement));

      if (currentY <= 80 || menuOpen || focusInside) {
        if (nav) nav.classList.remove('nav-hidden');
        if (mobileNav) mobileNav.classList.remove('nav-hidden');
      } else if (currentY > lastScrollY + DELTA) {
        if (nav) nav.classList.add('nav-hidden');
        if (mobileNav) mobileNav.classList.add('nav-hidden');
      } else if (currentY < lastScrollY - DELTA) {
        if (nav) nav.classList.remove('nav-hidden');
        if (mobileNav) mobileNav.classList.remove('nav-hidden');
      }

      lastScrollY = currentY;
      ticking = false;
    };

    window.addEventListener(
      'scroll',
      () => {
        if (!ticking) {
          window.requestAnimationFrame(updateNav);
          ticking = true;
        }
      },
      { passive: true }
    );
    updateNav();
  }

  // Mobile Admin Logout: close offcanvas first, then open confirmation modal
  const mobileLogoutBtn = document.getElementById('mobileAdminLogoutBtn');
  const logoutModalEl = document.getElementById('adminLogoutModal');
  if (mobileLogoutBtn && moreSheetEl && logoutModalEl && window.bootstrap) {
    mobileLogoutBtn.addEventListener('click', () => {
      const sheet = window.bootstrap.Offcanvas.getOrCreateInstance(moreSheetEl);
      moreSheetEl.addEventListener(
        'hidden.bs.offcanvas',
        () => {
          window.bootstrap.Modal.getOrCreateInstance(logoutModalEl).show();
        },
        { once: true }
      );
      sheet.hide();
    });
  }

  // Auto-close mobile drawer on link click or Escape key
  const primaryNav = document.getElementById('primaryNav');
  if (primaryNav && window.bootstrap) {
    primaryNav.querySelectorAll('.nav-link, .btn-nav-cta').forEach((link) => {
      link.addEventListener('click', () => {
        const instance = window.bootstrap.Collapse.getInstance(primaryNav);
        if (instance && primaryNav.classList.contains('show')) {
          instance.hide();
        }
      });
    });
    document.addEventListener('keydown', (e) => {
      if (e.key === 'Escape' && primaryNav.classList.contains('show')) {
        const instance = window.bootstrap.Collapse.getInstance(primaryNav);
        if (instance) instance.hide();
      }
    });
  }

  // Scroll-spy for landing page sections
  const anchorLinks = document.querySelectorAll('.nav-anchor[data-section]');
  if (anchorLinks.length && 'IntersectionObserver' in window) {
    const sectionMap = new Map();
    anchorLinks.forEach((link) => {
      const target = document.getElementById(link.getAttribute('data-section'));
      if (target) sectionMap.set(target, link);
    });
    if (sectionMap.size) {
      const observer = new IntersectionObserver(
        (entries) => {
          entries.forEach((entry) => {
            const link = sectionMap.get(entry.target);
            if (!link) return;
            if (entry.isIntersecting) {
              anchorLinks.forEach((l) => l.classList.remove('active'));
              link.classList.add('active');
            }
          });
        },
        { rootMargin: '-35% 0px -50% 0px', threshold: 0.05 }
      );
      sectionMap.forEach((_, el) => observer.observe(el));
    }
  }

  // Interactive Risk Intelligence sample switcher
  const samples = {
    routine: {
      tier: 'LOW RISK',
      tierClass: 'tier-low',
      low: 82,
      med: 14,
      high: 4,
      flags: ['Normal BP (< 120/80)', 'Glucose in Range', 'No Prior Flags']
    },
    elevated: {
      tier: 'MEDIUM RISK',
      tierClass: 'tier-medium',
      low: 22,
      med: 61,
      high: 17,
      flags: ['BMI ≥ 28', 'Borderline BP (135/88)', 'Moderate Cholesterol']
    },
    critical: {
      tier: 'HIGH RISK',
      tierClass: 'tier-high',
      low: 6,
      med: 18,
      high: 76,
      flags: ['Age > 65', 'Systolic BP ≥ 160', 'Elevated Glucose']
    }
  };

  const tabs = document.querySelectorAll('.sample-tab');
  const tierBadge = document.getElementById('previewTierBadge');
  const valLow = document.getElementById('valLow');
  const valMed = document.getElementById('valMed');
  const valHigh = document.getElementById('valHigh');
  const barLow = document.getElementById('barLow');
  const barMed = document.getElementById('barMed');
  const barHigh = document.getElementById('barHigh');
  const flagsWrap = document.getElementById('previewFlags');

  let activeSampleKey = 'critical';
  const prefersReducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  const renderBars = (low, med, high) => {
    valLow.textContent = `${low}%`;
    valMed.textContent = `${med}%`;
    valHigh.textContent = `${high}%`;
    barLow.style.width = `${low}%`;
    barMed.style.width = `${med}%`;
    barHigh.style.width = `${high}%`;
  };

  if (tabs.length && tierBadge && valLow && barLow && flagsWrap) {
    tabs.forEach((tab) => {
      tab.addEventListener('click', () => {
        const key = tab.getAttribute('data-sample');
        const data = samples[key];
        if (!data) return;
        activeSampleKey = key;

        tabs.forEach((t) => {
          t.classList.remove('active');
          t.setAttribute('aria-selected', 'false');
        });
        tab.classList.add('active');
        tab.setAttribute('aria-selected', 'true');

        tierBadge.textContent = data.tier;
        tierBadge.className = `risk-tier-pill ${data.tierClass}`;

        renderBars(data.low, data.med, data.high);

        flagsWrap.innerHTML = data.flags
          .map((f) => `<span class="flag-chip">${f}</span>`)
          .join('');
      });
    });

    if (!prefersReducedMotion) {
      setInterval(() => {
        const base = samples[activeSampleKey];
        if (!base) return;
        const delta = Math.floor(Math.random() * 5) - 2; // -2 to +2
        const low = Math.max(1, Math.min(97, base.low + delta));
        const med = Math.max(1, Math.min(97 - low, base.med - Math.round(delta / 2)));
        const high = Math.max(1, 100 - low - med);
        renderBars(low, med, high);
      }, 2200);
    }
  }
});
