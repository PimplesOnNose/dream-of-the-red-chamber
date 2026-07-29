/* ═══════════════════════════════════════════
   SONG DESIGN SYSTEM — JavaScript
   宋设计系统 · 交互
   ═══════════════════════════════════════════ */

(function() {
  'use strict';

  // =============================================
  // 1. THEME TOGGLE
  // =============================================
  window.sgToggleTheme = function() {
    const html = document.documentElement;
    const current = html.getAttribute('data-theme');
    const next = current === 'dark' ? 'light' : 'dark';
    html.setAttribute('data-theme', next);
    localStorage.setItem('sg-theme', next);
  };

  // Restore saved theme or respect OS preference
  (function initTheme() {
    const saved = localStorage.getItem('sg-theme');
    if (saved) {
      document.documentElement.setAttribute('data-theme', saved);
    } else if (window.matchMedia('(prefers-color-scheme: dark)').matches) {
      document.documentElement.setAttribute('data-theme', 'dark');
    }
  })();

  // =============================================
  // 2. SCROLL REVEAL
  // =============================================
  function initScrollReveal() {
    const revealObserver = new IntersectionObserver((entries) => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          entry.target.classList.add('revealed');
          entry.target.classList.add('sg-reveal--visible');
          revealObserver.unobserve(entry.target);
        }
      });
    }, { threshold: 0.1, rootMargin: '0px 0px -40px 0px' });

    document.querySelectorAll('.sg-reveal').forEach(el => revealObserver.observe(el));
  }

  // =============================================
  // 3. TOAST
  // =============================================
  function initToast() {
    if (!document.querySelector('.sg-toast')) {
      const toast = document.createElement('div');
      toast.className = 'sg-toast';
      toast.innerHTML = '<span class="sg-toast__message"></span>';
      document.body.appendChild(toast);
    }
  }

  window.sgToast = function(message) {
    const toast = document.querySelector('.sg-toast');
    if (!toast) return;
    const msg = toast.querySelector('.sg-toast__message');
    msg.textContent = message;
    toast.classList.add('sg-toast--visible');
    setTimeout(() => toast.classList.remove('sg-toast--visible'), 2500);
  };

  window.sgCopyColor = function(color) {
    navigator.clipboard.writeText(color.trim())
      .then(() => window.sgToast && window.sgToast('Copied: ' + color.trim()))
      .catch(() => window.sgToast && window.sgToast('Color: ' + color.trim()));
  };

  // =============================================
  // 4. MOBILE MENU
  // =============================================
  function initMobileMenu() {
    const btn = document.querySelector('.sg-nav__mobile-btn');
    const menu = document.querySelector('.sg-nav-mobile');
    if (!btn || !menu) return;

    btn.addEventListener('click', () => {
      menu.classList.toggle('sg-nav-mobile--open');
    });

    menu.querySelectorAll('.sg-nav-mobile__link').forEach(link => {
      link.addEventListener('click', () => {
        menu.classList.remove('sg-nav-mobile--open');
      });
    });
  }

  // =============================================
  // 5. BACK TO TOP
  // =============================================
  function initBackToTop() {
    const btn = document.querySelector('.sg-back-to-top');
    if (!btn) return;

    window.addEventListener('scroll', () => {
      if (window.scrollY > 500) {
        btn.classList.add('sg-back-to-top--visible');
      } else {
        btn.classList.remove('sg-back-to-top--visible');
      }
    });

    btn.addEventListener('click', () => {
      window.scrollTo({ top: 0, behavior: 'smooth' });
    });
  }

  // =============================================
  // 6. ACTIVE NAV LINK
  // =============================================
  function initActiveNav() {
    const sections = document.querySelectorAll('section[id]');
    const navLinks = document.querySelectorAll('.sg-nav__link');
    if (!sections.length || !navLinks.length) return;

    window.addEventListener('scroll', () => {
      let current = '';
      sections.forEach(section => {
        if (window.scrollY >= section.offsetTop - 100) {
          current = section.getAttribute('id');
        }
      });
      navLinks.forEach(link => {
        link.style.opacity = link.getAttribute('href') === '#' + current ? '1' : '';
      });
    });
  }

  // =============================================
  // 7. ALERT DISMISS
  // =============================================
  window.sgDismissAlert = function(btn) {
    const alert = btn.closest('.sg-alert');
    if (alert) alert.classList.add('dismissed');
  };

  window.sgResetAlerts = function() {
    document.querySelectorAll('.sg-alert.dismissed').forEach(a => a.classList.remove('dismissed'));
  };

  // =============================================
  // 8. AUDIO PLAYER
  // =============================================
  function initAudioPlayer() {
    const playBtn = document.querySelector('.sg-player__play-btn');
    const eqBars = document.querySelectorAll('.sg-equalizer__bar');
    if (!playBtn) return;

    let isPlaying = false;
    let eqInterval = null;

    window.sgTogglePlay = function() {
      isPlaying = !isPlaying;
      if (isPlaying) {
        eqInterval = setInterval(() => {
          eqBars.forEach(bar => {
            bar.style.height = (Math.random() * 10 + 2) + 'px';
          });
        }, 150);
        playBtn.classList.add('sg-player__btn--playing');
      } else {
        clearInterval(eqInterval);
        eqBars.forEach(bar => bar.style.height = '3px');
        playBtn.classList.remove('sg-player__btn--playing');
      }
    };

    playBtn.addEventListener('click', window.sgTogglePlay);
  }

  // =============================================
  // 9. INITIALIZE
  // =============================================
  document.addEventListener('DOMContentLoaded', function() {
    initScrollReveal();
    initToast();
    initMobileMenu();
    initBackToTop();
    initActiveNav();
    initAudioPlayer();
  });

})();
