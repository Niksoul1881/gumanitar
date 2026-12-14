'use strict';

(function () {const sources = document.currentScript.dataset.scripts.split(' ');
  let started = false;
  let earlyAction;
  let observer;
  let timer;

  function start() {
    if (started) return;
    if (document.readyState === 'loading') {
      document.addEventListener('DOMContentLoaded', start, { once: true });
      return;
    }
    started = true;
    clearTimeout(timer);
    observer?.disconnect();
    for (const source of sources) {
      const script = document.createElement('script');
      script.async = false;
      script.src = source;
      document.head.append(script);
    }
  }

  // Keep the latest action if someone uses the controls before startup completes.
  function rememberClick(event) {
    const button = event.target?.closest?.('button');
    if (!button || button.disabled || button.onclick) return;
    event.preventDefault();
    earlyAction = button;
    start();
  }

  function rememberSearch(event) {
    if (!(event.metaKey || event.ctrlKey) || event.key.toLowerCase() !== 'k') return;
    event.preventDefault();
    earlyAction = 'search';
    start();
  }

  window.addEventListener('click', rememberClick, true);
  window.addEventListener('keydown', rememberSearch, true);
  document.addEventListener('encyclopedia-ready', () => {
    window.removeEventListener('click', rememberClick, true);
    window.removeEventListener('keydown', rememberSearch, true);
    if (earlyAction === 'search') {
      const buttons = ['jump-search', 'mobile-search'].map(id => document.getElementById(id));
      buttons.find(button => button?.getClientRects().length)?.click();
    } else if (earlyAction?.isConnected && earlyAction.getClientRects().length) {
      earlyAction.click();
    }
  }, { once: true });

  if (location.hash && location.hash !== '#area-map-title') start();
  else if (window.PerformanceObserver?.supportedEntryTypes?.includes('paint')) {
    observer = new PerformanceObserver(entries => {
      if (entries.getEntries().some(entry => entry.name === 'first-contentful-paint')) start();
    });
    observer.observe({ type: 'paint', buffered: true });
  } else {
    requestAnimationFrame(() => requestAnimationFrame(start));
  }
  if (!started) timer = setTimeout(start, 1200);
})();
