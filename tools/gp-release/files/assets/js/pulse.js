(() => {
  if (!window.saPulse || !window.fetch || !window.crypto) return;
  const online = document.querySelector('[data-sa-total="online"]');
  const home = !!online;
  let tab = Array.from(crypto.getRandomValues(new Uint8Array(12)), n => n.toString(16).padStart(2, '0')).join('');
  let last = 0;
  try {
    const prior = JSON.parse(sessionStorage.getItem('sa-pulse'));
    if (prior && Date.now() - prior.time < 180000 && /^[a-f0-9]{24}$/.test(prior.tab)) {
      tab = prior.tab;
      if (!home) last = prior.time;
    }
  } catch (_) { /* Storage disabled: count this page only. */ }
  async function pulse() {
    if (document.hidden || Date.now() - last < 55000) return;
    last = Date.now();
    try {
      const res = await fetch(saPulse.url, {method:'POST', cache:'no-store', credentials:'omit',
        referrerPolicy:'no-referrer', headers:{'Content-Type':'application/json'}, body:JSON.stringify({tab, home})});
      if (!res.ok) throw Error();
      const data = await res.json();
      if (home) document.querySelectorAll('[data-sa-total]').forEach(node => {
        const n = data[node.dataset.saTotal];
        if (Number.isInteger(n) && n >= 0) node.textContent = n.toLocaleString('fa-IR');
      });
    } catch (_) { if (online) online.textContent = '—'; return; }
    try { sessionStorage.setItem('sa-pulse', JSON.stringify({tab, time:last})); } catch (_) {}
  }
  pulse();
  setInterval(pulse, 60000);
  document.addEventListener('visibilitychange', pulse);
})();
