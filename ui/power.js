/* Botón de apagado visible en toda la interfaz, con confirmación. */
(() => {
  if (document.getElementById('powerbtn')) return;

  const css = document.createElement('style');
  css.textContent = `
    .powerbtn{position:fixed;top:32px;right:132px;height:58px;padding:0 20px 0 14px;
      border-radius:29px;border:3px solid var(--err,#B53345);background:var(--surface,#fff);
      color:var(--err,#B53345);display:flex;align-items:center;gap:10px;font:inherit;
      font-size:15px;font-weight:700;letter-spacing:1.4px;cursor:pointer;z-index:110;
      box-shadow:0 8px 24px rgba(41,35,68,.14)}
    .powerbtn svg{width:26px;height:26px;flex:none}
    .powerbtn:hover{background:var(--err,#B53345);color:#fff}
    #powerconfirm{position:fixed;inset:0;z-index:300;display:none;place-items:center;
      padding:24px;background:rgba(20,16,35,.58)}
    #powerconfirm.on{display:grid}
    .powercard{width:min(620px,100%);background:var(--surface,#fff);
      border:4px solid var(--err,#B53345);border-radius:28px;padding:30px 34px;
      box-shadow:0 28px 80px rgba(41,35,68,.28);display:grid;gap:14px;
      text-align:center;color:var(--text,#292344)}
    .powercard h2{font-size:30px;line-height:1.15;letter-spacing:.5px}
    .powercard p{font-size:16px;color:var(--muted,#6E6890);font-weight:700;letter-spacing:.5px}
    .poweractions{display:flex;gap:14px;justify-content:center;flex-wrap:wrap;margin-top:6px}
    .poweractions button{border-radius:16px;font:inherit;font-size:17px;font-weight:700;
      padding:14px 26px;cursor:pointer;letter-spacing:.6px}
    #powercancel{background:var(--surface,#fff);color:var(--text,#292344);border:3px solid #d9d3ee}
    #powercancel:hover{border-color:var(--accent,#6441C8)}
    #powerok{background:var(--err,#B53345);color:#fff;border:3px solid var(--err,#B53345)}
    #powerok:disabled,#powercancel:disabled{opacity:.55;cursor:default}
    #powermsg{min-height:18px;font-size:14px;font-weight:700;color:var(--err,#B53345)}
    @media (max-width:900px){
      .powerbtn{top:14px;right:88px;height:48px;padding:0 14px;font-size:12px}
      .powerbtn svg{width:22px;height:22px}
      .powercard h2{font-size:24px}
    }
  `;
  document.head.appendChild(css);

  const btn = document.createElement('button');
  btn.id = 'powerbtn';
  btn.type = 'button';
  btn.className = 'powerbtn';
  btn.title = 'APAGAR EL TÓTEM';
  btn.setAttribute('aria-label', 'Apagar el tótem');
  btn.innerHTML = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"><path d="M12 3v9"/><path d="M6.3 6.3a8 8 0 1 0 11.4 0"/></svg><span>APAGAR</span>';
  document.body.appendChild(btn);

  const modal = document.createElement('div');
  modal.id = 'powerconfirm';
  modal.setAttribute('role', 'dialog');
  modal.setAttribute('aria-modal', 'true');
  modal.setAttribute('aria-labelledby', 'powertitle');
  modal.innerHTML = `<div class="powercard">
    <h2 id="powertitle">¿SEGURO QUE QUERÉS APAGAR?</h2>
    <p>EL TÓTEM SE VA A APAGAR.</p>
    <div class="poweractions">
      <button id="powercancel" type="button">CANCELAR</button>
      <button id="powerok" type="button">SÍ, APAGAR</button>
    </div>
    <p id="powermsg"></p>
  </div>`;
  document.body.appendChild(modal);

  const msg = modal.querySelector('#powermsg');
  const cancel = modal.querySelector('#powercancel');
  const ok = modal.querySelector('#powerok');
  const close = () => {
    modal.classList.remove('on');
    msg.textContent = '';
    ok.disabled = false;
    cancel.disabled = false;
    btn.focus();
  };
  btn.addEventListener('click', () => {
    modal.classList.add('on');
    msg.textContent = '';
    ok.disabled = false;
    cancel.disabled = false;
    cancel.focus();
  });
  cancel.addEventListener('click', close);
  modal.addEventListener('click', (event) => {
    if (event.target === modal) close();
  });
  document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape' && modal.classList.contains('on')) close();
  });
  ok.addEventListener('click', async () => {
    ok.disabled = true;
    cancel.disabled = true;
    msg.textContent = 'APAGANDO...';
    try {
      const response = await fetch('/api/poweroff', {method: 'POST'});
      if (!response.ok) throw new Error('poweroff failed');
      msg.textContent = 'APAGANDO...';
    } catch (error) {
      msg.textContent = 'NO SE PUDO APAGAR. PROBÁ DE NUEVO.';
      ok.disabled = false;
      cancel.disabled = false;
    }
  });
})();
