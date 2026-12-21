// Menu, formulário, baú e medição (só depois do consentimento).
document.documentElement.classList.add('js');
const $ = (s, r = document) => r.querySelector(s);
const meta = (n) => $(`meta[name="${n}"]`)?.content || '';

/* menu do celular */
const menu = $('#menu'), abre = $('.abre-menu');
abre?.addEventListener('click', () => {
  const a = menu.classList.toggle('aberto');
  abre.setAttribute('aria-expanded', a);
  abre.textContent = a ? 'Fechar' : 'Menu';
});
menu?.addEventListener('click', (e) => { if (e.target.closest('a') && menu.classList.contains('aberto')) abre.click(); });

/* Google Analytics 4: nada é carregado antes do "Aceitar" */
const NO_AR = /(^|\.)stephanieoficial\.(com\.br|onrender\.com)$/.test(location.hostname);
const GA = NO_AR ? 'G-HRLK2GFRGV' : '', CHAVE = 'consentimento-medicao';
const guarda = { le() { try { return localStorage.getItem(CHAVE); } catch { return null; } }, poe(v) { try { localStorage.setItem(CHAVE, v); } catch {} } };
let ligado = false;
function mede(nome, dados = {}) { if (ligado) window.gtag('event', nome, dados); }
function ligaGA() {
  if (ligado || !GA) return;
  ligado = true;
  window.dataLayer = window.dataLayer || [];
  window.gtag = function () { window.dataLayer.push(arguments); };
  window.gtag('js', new Date());
  window.gtag('config', GA);
  const s = document.createElement('script');
  s.async = true; s.src = `https://www.googletagmanager.com/gtag/js?id=${encodeURIComponent(GA)}`;
  document.head.append(s);
}
const aviso = $('.aviso');
if (GA && aviso) {
  if (guarda.le() === 'sim') ligaGA();
  else if (guarda.le() !== 'nao') aviso.hidden = false;
  aviso.addEventListener('click', (e) => {
    const r = e.target.closest('button')?.value; if (!r) return;
    guarda.poe(r); aviso.hidden = true;
    if (r === 'sim') ligaGA();
    else if (ligado) { window[`ga-disable-${GA}`] = true; ligado = false; }
  });
  document.querySelectorAll('.rever-cookies').forEach((b) => { b.hidden = false; b.addEventListener('click', () => { aviso.hidden = false; }); });
}
document.addEventListener('click', (e) => {
  const a = e.target.closest('a[href]'); if (!a) return;
  if (a.href.includes('wa.me')) mede('contato_whatsapp', { local: a.dataset.local || 'pagina' });
  else if (a.protocol === 'mailto:') mede('contato_email');
  else if (a.dataset.rede) mede('visita_rede_social', { rede: a.dataset.rede });
});

/* formulário: monta a mensagem e abre o WhatsApp */
const form = $('#briefing');
form?.addEventListener('submit', (e) => {
  e.preventDefault();
  const nome = form.nome.value.trim(), msg = form.mensagem.value.trim(), erro = $('.erro', form);
  if (!nome || !msg) {
    erro.textContent = !nome ? 'Informe o seu nome ou o nome da marca.' : 'Descreva brevemente o projeto.';
    (!nome ? form.nome : form.mensagem).focus();
    return;
  }
  erro.textContent = '';
  const texto = `Olá, Stephanie.\n\nNome ou marca: ${nome}\nServiço: ${form.servico.value}\n\n${msg}`;
  const a = document.createElement('a');
  a.href = `https://wa.me/${form.dataset.fone}?text=${encodeURIComponent(texto)}`;
  a.target = '_blank'; a.rel = 'noopener'; a.dataset.local = 'formulario';
  document.body.append(a); a.click(); a.remove();
});

/* perguntas */
const lista = [...document.querySelectorAll('.perguntas details')];
lista.forEach((d) => d.addEventListener('toggle', () => { if (d.open) mede('abriu_pergunta', { pergunta: $('summary', d).textContent.trim() }); }));

/* baú 3D: só carrega quando está perto da tela */
const cena = $('#bau-3d');
if (cena) {
  const tirar = $('#tirar'), fechar = $('#fechar'), aviso3d = $('#bau-aviso');
  const vigia = new IntersectionObserver(async ([e]) => {
    if (!e.isIntersecting) return;
    vigia.disconnect();
    try {
      await document.fonts?.load('40px Tenor');
      const { criaBau } = await import('./bau.js');
      const bau = criaBau(cena, lista.map((d) => $('summary', d).textContent.trim()), (i, aberto) => {
        lista.forEach((d, n) => { d.open = n === i; });
        tirar.textContent = aberto ? 'Tirar outra pergunta' : 'Abrir o baú';
        fechar.hidden = !aberto;
        aviso3d.textContent = i < 0 ? '' : `Pergunta aberta na lista: ${$('summary', lista[i]).textContent}`;
      });
      tirar.addEventListener('click', bau.tira);
      fechar.addEventListener('click', () => { bau.fecha(); tirar.focus(); });
      tirar.parentElement.hidden = false;
      cena.dataset.pronto = '1';
    } catch { cena.remove(); } // sem WebGL a lista de perguntas continua funcionando
  }, { rootMargin: '600px' });
  vigia.observe(cena);
}
