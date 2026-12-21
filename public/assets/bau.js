// Baú de viagem em 3D: clique para abrir e tirar uma pergunta, arraste para girar.
import * as T from './vendor/three.module.min.js';

const parado = matchMedia('(prefers-reduced-motion: reduce)').matches;

export function criaBau(cena, perguntas, aoTirar) {
  const render = new T.WebGLRenderer({ antialias: true, alpha: true });
  render.setPixelRatio(Math.min(devicePixelRatio, 2));
  render.shadowMap.enabled = true;
  render.toneMapping = T.ACESFilmicToneMapping;
  render.toneMappingExposure = 1.2;
  cena.append(render.domElement);
  render.domElement.setAttribute('aria-hidden', 'true');

  const mundo = new T.Scene();
  const camera = new T.PerspectiveCamera(30, 1, .1, 60);

  // ambiente simples de estúdio, para o metal ter o que refletir
  const estudio = new T.Scene();
  estudio.background = new T.Color(0x9c8f80);
  const painel = (x, y, z, w, h, f) => {
    const m = new T.Mesh(new T.PlaneGeometry(w, h), new T.MeshBasicMaterial({ color: new T.Color(f, f, f), side: T.DoubleSide }));
    m.position.set(x, y, z); m.lookAt(0, 0, 0); estudio.add(m);
  };
  painel(-6, 5, 4, 6, 5, 5); painel(7, 3, 3, 3, 7, 3); painel(0, 8, -2, 8, 4, 4); painel(0, -5, 0, 14, 14, .25); painel(-1, 1.5, 9, 7, 5, 2.2);
  const pmrem = new T.PMREMGenerator(render);
  mundo.environment = pmrem.fromScene(estudio, .03).texture;
  mundo.environmentIntensity = .55;

  const luz = new T.DirectionalLight(0xfff3e2, 2.6);
  luz.position.set(-3.5, 6, 4.5); luz.castShadow = true;
  luz.shadow.mapSize.set(1024, 1024); luz.shadow.radius = 6; luz.shadow.bias = -.0006; luz.shadow.normalBias = .02;
  Object.assign(luz.shadow.camera, { left: -4, right: 4, top: 4, bottom: -4 });
  mundo.add(luz);

  const textura = (w, h, pinta, repete) => {
    const c = document.createElement('canvas'); c.width = w; c.height = h;
    pinta(c.getContext('2d'), w, h);
    const t = new T.CanvasTexture(c); t.anisotropy = 8;
    if (repete) { t.wrapS = t.wrapT = T.RepeatWrapping; t.repeat.set(...repete); }
    return t;
  };
  const grao = textura(256, 256, (g, w, h) => {
    g.fillStyle = '#808080'; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 5200; i++) {
      const v = 95 + Math.random() * 70 | 0;
      g.fillStyle = `rgb(${v},${v},${v})`;
      g.beginPath(); g.ellipse(Math.random() * w, Math.random() * h, 1 + Math.random() * 2.4, 1 + Math.random() * 1.6, Math.random() * 3, 0, 7); g.fill();
    }
  }, [2, 2]);
  // estampa própria: leques art déco em marfim, caramelo e café
  const lona = (rx, ry) => {
    const t = textura(768, 768, (g, w, h) => {
      const n = 6, r = w / n / 2, FUNDOS = ['#fff3dd', '#f1d3a8'];
      g.fillStyle = FUNDOS[0]; g.fillRect(0, 0, w, h);
      for (let l = -1; l <= n * 2 + 2; l++) for (let c = -1; c <= n; c++) {
        const x = c * 2 * r + (((l % 2) + 2) % 2 ? r : 0), y = l * r;
        const arco = (q, cor, enche) => { g.beginPath(); g.arc(x, y, q, 0, 7); if (enche) { g.fillStyle = cor; g.fill(); } else { g.strokeStyle = cor; g.stroke(); } };
        arco(r, FUNDOS[((l % 2) + 2) % 2], true);
        g.lineWidth = 5; arco(r - 3, '#8a5128');
        g.lineWidth = 3; arco(r * .74, '#b87a3c'); arco(r * .5, '#b87a3c');
        arco(r * .24, '#8a5128', true);
      }
    }, [rx, ry]);
    t.colorSpace = T.SRGBColorSpace;
    return new T.MeshStandardMaterial({ map: t, roughness: .6, bumpMap: grao, bumpScale: .25 });
  };
  const capitone = textura(256, 256, (g, w, h) => {
    g.fillStyle = '#e3a98c'; g.fillRect(0, 0, w, h);
    g.lineWidth = 7; g.strokeStyle = '#c98a6c';
    g.beginPath(); g.moveTo(0, 0); g.lineTo(w, h); g.moveTo(w, 0); g.lineTo(0, h); g.stroke();
    g.lineWidth = 3; g.strokeStyle = '#f3c9b2';
    g.beginPath(); g.moveTo(7, 0); g.lineTo(w, h - 7); g.moveTo(w - 7, 0); g.lineTo(0, h - 7); g.stroke();
    g.fillStyle = '#c9a055'; for (const [x, y] of [[0, 0], [w, 0], [0, h], [w, h], [w / 2, h / 2]]) { g.beginPath(); g.arc(x, y, 13, 0, 7); g.fill(); }
  }, [5, 2]);
  capitone.colorSpace = T.SRGBColorSpace;

  const frenteL = lona(2.4, .98), ladoL = lona(1.4, .98), topoL = lona(2.4, 1.4), tFrente = lona(2.4, .45), tLado = lona(1.4, .45);
  const couro = new T.MeshStandardMaterial({ color: 0x7d4a28, roughness: .5, bumpMap: grao, bumpScale: .8 });
  const madeira = new T.MeshStandardMaterial({ color: 0xdcb582, roughness: .5 });
  const ouro = new T.MeshStandardMaterial({ color: 0xffb95e, metalness: .75, roughness: .28, envMapIntensity: 2.6 });
  const forro = new T.MeshStandardMaterial({ map: capitone, roughness: .9 });

  const L = 3.3, P = 1.9, A = 1.35, B = .62, E = .07;
  const bau = new T.Group(); mundo.add(bau);
  const caixa = (pai, w, h, d, x, y, z, mat) => {
    const m = new T.Mesh(new T.BoxGeometry(w, h, d), mat);
    m.position.set(x, y, z); m.castShadow = m.receiveShadow = true; pai.add(m); return m;
  };
  // caixa oca: fora de lona estampada, dentro em capitonê
  const concha = (pai, alt, base, emCima, fr, la) => {
    const y = base + alt / 2;
    caixa(pai, L, alt, E, 0, y, P / 2 - E / 2, fr); caixa(pai, L, alt, E, 0, y, -P / 2 + E / 2, fr);
    caixa(pai, E, alt, P, -L / 2 + E / 2, y, 0, la); caixa(pai, E, alt, P, L / 2 - E / 2, y, 0, la);
    caixa(pai, L, E, P, 0, emCima ? base + alt - E / 2 : base + E / 2, 0, topoL);
    const f = .012, li = L - 2 * E - f, pi = P - 2 * E - f, ai = alt - E;
    const yi = emCima ? base + ai / 2 : base + E + ai / 2;
    caixa(pai, li, ai, f, 0, yi, pi / 2, forro); caixa(pai, li, ai, f, 0, yi, -pi / 2, forro);
    caixa(pai, f, ai, pi, li / 2, yi, 0, forro); caixa(pai, f, ai, pi, -li / 2, yi, 0, forro);
    caixa(pai, li, f, pi, 0, emCima ? base + alt - E - f : base + E + f, 0, forro);
  };
  const corpo = new T.Group(); bau.add(corpo); concha(corpo, A, 0, false, frenteL, ladoL);
  const tampa = new T.Group(); tampa.position.set(0, A, -P / 2); bau.add(tampa);
  const casca = new T.Group(); casca.position.z = P / 2; tampa.add(casca); concha(casca, B, .012, true, tFrente, tLado);

  // tachas de latão em série
  const tachas = (pai, pts) => {
    const m = new T.InstancedMesh(new T.SphereGeometry(.024, 10, 6), ouro, pts.length), q = new T.Matrix4();
    pts.forEach((p, i) => m.setMatrixAt(i, q.makeTranslation(...p))); pai.add(m);
  };
  const serie = (n, f) => Array.from({ length: n }, (_, i) => f((i + .5) / n - .5));

  // debrum de couro em todas as arestas, com tachas
  const G = .15, F = .035;
  const debrum = (pai, y0, y1) => {
    const h = y1 - y0, ym = (y0 + y1) / 2, pts = [];
    for (const sz of [-1, 1]) {
      const z = sz * (P / 2 + F / 2 - .004);
      for (const y of [y0 + G / 2, y1 - G / 2]) { caixa(pai, L + F * 2, G, F, 0, y, z, couro); pts.push(...serie(26, (u) => [u * (L - .3), y, sz * (P / 2 + F)])); }
      for (const sx of [-1, 1]) caixa(pai, G, h, F, sx * (L / 2 - G / 2 + F), ym, z, couro);
    }
    for (const sx of [-1, 1]) {
      const x = sx * (L / 2 + F / 2 - .004);
      for (const y of [y0 + G / 2, y1 - G / 2]) { caixa(pai, F, G, P + F, x, y, 0, couro); pts.push(...serie(15, (u) => [sx * (L / 2 + F), y, u * (P - .3)])); }
      for (const sz of [-1, 1]) caixa(pai, F, h, G, x, ym, sz * (P / 2 - G / 2 + F), couro);
    }
    tachas(pai, pts);
  };
  debrum(corpo, 0, A); debrum(casca, .012, B + .012);
  const yT = B + .012 + F / 2;
  for (const sz of [-1, 1]) caixa(casca, L + F, F, G, 0, yT, sz * (P / 2 - G / 2 + F), couro);
  for (const sx of [-1, 1]) caixa(casca, G, F, P + F, sx * (L / 2 - G / 2 + F), yT, 0, couro);
  for (const x of [-.95, 0, .95]) { caixa(casca, .13, .06, P, x, yT + .005, 0, madeira); tachas(casca, serie(9, (u) => [x, yT + .04, u * (P - .4)])); }

  // cantoneiras, ferragens e alças
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) {
    caixa(corpo, .3, .3, .3, sx * (L / 2 - .1), .14, sz * (P / 2 - .1), ouro);
    caixa(casca, .3, .3, .3, sx * (L / 2 - .1), B - .09, sz * (P / 2 - .1), ouro);
    const pe = new T.Mesh(new T.SphereGeometry(.09, 18, 12), ouro); pe.position.set(sx * (L / 2 - .16), -.03, sz * (P / 2 - .16)); corpo.add(pe);
  }
  for (const s of [-1, 1]) {
    const x = s * .95, z = P / 2 + F;
    caixa(corpo, .26, .36, .05, x, A - .2, z + .02, ouro);
    caixa(casca, .15, .34, .05, x, .06, z + .05, ouro);
    const alca = new T.Mesh(new T.TorusGeometry(.26, .05, 14, 30, Math.PI), couro);
    alca.position.set(s * (L / 2 + F + .02), .82, 0); alca.rotation.set(Math.PI, Math.PI / 2, 0); alca.castShadow = true; corpo.add(alca);
    for (const k of [-1, 1]) caixa(corpo, .05, .16, .14, s * (L / 2 + F + .01), .84, k * .26, ouro);
  }
  const disco = (pai, r, e, x, y, z, mat) => { const m = new T.Mesh(new T.CylinderGeometry(r, r, e, 40), mat); m.rotation.x = Math.PI / 2; m.position.set(x, y, z); m.castShadow = true; pai.add(m); return m; };
  disco(corpo, .17, .07, 0, A - .17, P / 2 + F + .02, ouro);
  caixa(casca, .16, .34, .05, 0, .03, P / 2 + F + .06, ouro);
  disco(casca, .035, .02, 0, -.07, P / 2 + F + .09, couro);

  // medalhão com a sigla
  const sigla = textura(512, 512, (g, w, h) => {
    g.fillStyle = '#4a2c1a'; g.fillRect(0, 0, w, h); g.strokeStyle = '#fbf0dc'; g.lineWidth = 9;
    g.beginPath(); g.arc(w / 2, h / 2, 218, 0, 7); g.stroke();
    g.fillStyle = '#fbf0dc'; g.font = '210px Tenor, Optima, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('ST', w / 2, h / 2 + 10);
  });
  sigla.colorSpace = T.SRGBColorSpace;
  disco(corpo, .41, .03, 0, .5, P / 2 + .012, ouro);
  const med = new T.Mesh(new T.CircleGeometry(.365, 56), new T.MeshStandardMaterial({ map: sigla, roughness: .6 }));
  med.position.set(0, .5, P / 2 + .032); corpo.add(med);

  // chapeleira ao lado, para compor a bagagem
  const chap = new T.Group(); chap.position.set(1.95, 0, 1.15); bau.add(chap);
  const cil = (r, h, y, mat) => { const m = new T.Mesh(new T.CylinderGeometry(r, r, h, 56), mat); m.position.y = y; m.castShadow = m.receiveShadow = true; chap.add(m); };
  const lC = lona(1.9, .5), claro = new T.MeshStandardMaterial({ color: 0xe9c79c, roughness: .6 });
  cil(.6, .62, .31, lC); cil(.615, .07, .035, couro); cil(.63, .2, .68, claro); cil(.64, .035, .6, ouro); cil(.64, .03, .775, couro);
  const alcaC = new T.Mesh(new T.TorusGeometry(.2, .03, 12, 28, Math.PI), couro); alcaC.position.y = .79; alcaC.rotation.y = .5; alcaC.castShadow = true; chap.add(alcaC);

  const chao = new T.Mesh(new T.PlaneGeometry(14, 14), new T.ShadowMaterial({ opacity: .2 }));
  chao.rotation.x = -Math.PI / 2; chao.receiveShadow = true; mundo.add(chao);

  // cartões
  const papel = new T.MeshStandardMaterial({ color: 0xfffaf0, roughness: .85 });
  const rosto = (txt) => {
    const t = textura(768, 480, (g, w, h) => {
      g.fillStyle = '#fffaf0'; g.fillRect(0, 0, w, h);
      g.strokeStyle = '#c9a055'; g.lineWidth = 5; g.strokeRect(26, 26, w - 52, h - 52);
      g.fillStyle = '#3b261a'; g.textAlign = 'center'; g.textBaseline = 'middle';
      let corpoTxt = 74, linhas;
      do {
        corpoTxt -= 4; g.font = `${corpoTxt}px Tenor, Optima, sans-serif`; linhas = [''];
        for (const p of txt.split(' ')) {
          const teste = (linhas.at(-1) + ' ' + p).trim();
          if (g.measureText(teste).width > w - 130) linhas.push(p); else linhas[linhas.length - 1] = teste;
        }
      } while (linhas.length * corpoTxt * 1.12 > h - 120);
      linhas.forEach((l, i) => g.fillText(l, w / 2, h / 2 + (i - (linhas.length - 1) / 2) * corpoTxt * 1.12));
    });
    t.colorSpace = T.SRGBColorSpace; return t;
  };
  const cartoes = perguntas.map((q, i) => {
    const arte = rosto(q);
    const frente = new T.MeshStandardMaterial({ map: arte, emissiveMap: arte, emissive: 0xffffff, emissiveIntensity: .45, roughness: .85 });
    const m = new T.Mesh(new T.BoxGeometry(1.76, 1.1, .018), [papel, papel, papel, papel, frente, papel]);
    m.castShadow = true;
    m.userData = { casa: new T.Vector3((i % 2 ? .08 : -.08), .68, -.62 + i * (1.2 / perguntas.length)), fora: 0, i };
    m.position.copy(m.userData.casa); m.rotation.x = -.12; bau.add(m);
    return m;
  });

  let aberto = 0, alvoAberto = 0, escolhido = -1;
  let giro = -.36, alvoGiro = -.36, arrasto = null, visivel = true, pedido = 0, antes = 0;
  const fora = new T.Vector3(), dirCam = new T.Quaternion(), casaQ = new T.Quaternion(), aux = new T.Quaternion();

  const passo = (agora) => {
    pedido = 0;
    const dt = Math.min((agora - antes) / 1000, .05) || .016; antes = agora;
    const k = parado ? 1 : 1 - Math.exp(-dt * 5);
    aberto += (alvoAberto - aberto) * k;
    giro += (alvoGiro - giro) * (parado ? 1 : 1 - Math.exp(-dt * 8));
    let mexe = Math.abs(alvoAberto - aberto) > .001 || Math.abs(alvoGiro - giro) > .001;
    tampa.rotation.x = -aberto * 1.9;
    bau.rotation.y = giro;
    for (const c of cartoes) {
      const u = c.userData, quer = u.i === escolhido && aberto > .45 ? 1 : 0;
      u.fora += (quer - u.fora) * (parado ? 1 : k * .8);
      if (Math.abs(quer - u.fora) > .001) mexe = true;
      fora.set(0, 2.42, 1.15);
      const f = u.fora;
      c.position.lerpVectors(u.casa, fora, f);
      c.position.y += Math.sin(f * Math.PI) * .7;
      c.scale.setScalar(1 + f * .34);
      casaQ.setFromEuler(new T.Euler(-.12, 0, 0));
      dirCam.setFromAxisAngle(new T.Vector3(0, 1, 0), -giro).multiply(aux.copy(camera.quaternion));
      c.quaternion.slerpQuaternions(casaQ, dirCam, f);
    }
    render.render(mundo, camera);
    if (mexe && visivel) agenda();
  };
  const agenda = () => { pedido ||= requestAnimationFrame(passo); };

  new ResizeObserver(() => {
    const w = cena.clientWidth, h = cena.clientHeight; if (!w || !h) return;
    render.setSize(w, h, false);
    camera.aspect = w / h;
    const dist = Math.max(8.9, 9.6 / Math.min(camera.aspect, 1.1));
    camera.position.set(0, 1.5 + dist * .3, dist);
    camera.lookAt(.12, 1.3, 0);
    camera.updateProjectionMatrix(); camera.updateMatrixWorld();
    agenda();
  }).observe(cena);
  new IntersectionObserver(([e]) => { visivel = e.isIntersecting; if (visivel) agenda(); }).observe(cena);

  const tira1 = () => {
    alvoAberto = 1; escolhido = (escolhido + 1) % perguntas.length;
    agenda(); aoTirar(escolhido, true);
  };
  const fecha = () => { alvoAberto = 0; escolhido = -1; agenda(); aoTirar(-1, false); };

  cena.addEventListener('pointerdown', (e) => { arrasto = { x: e.clientX, g: alvoGiro, andou: 0 }; });
  addEventListener('pointermove', (e) => {
    if (!arrasto) return;
    const d = e.clientX - arrasto.x; arrasto.andou = Math.max(arrasto.andou, Math.abs(d));
    alvoGiro = Math.max(-1.15, Math.min(1.15, arrasto.g + d * .008)); agenda();
  });
  addEventListener('pointerup', (e) => {
    if (arrasto && arrasto.andou < 6 && cena.contains(e.target)) tira1();
    arrasto = null;
  });
  addEventListener('pointercancel', () => { arrasto = null; });

  return { tira: tira1, fecha };
}
