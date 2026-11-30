// Elementi della serie "El mensaje" condivisi tra le parti (richiede lib.js)

function mix(a, b, k) {
  const p = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
  const A = p(a), B = p(b);
  return 'rgb(' + A.map((v, i) => Math.round(lerp(v, B[i], k))).join(',') + ')';
}

// ---------- telefono ----------
// P = { msgs:[{t,text,ora,me,sys,red}], status(t), input(t)->{text,color,cursor}, sub(t) }
function wrapText(text, maxW) {
  const words = text.split(' '), lines = [];
  let cur = '';
  words.forEach(w => {
    const tryS = cur ? cur + ' ' + w : w;
    if (ctx.measureText(tryS).width > maxW && cur) { lines.push(cur); cur = w; } else cur = tryS;
  });
  lines.push(cur);
  return lines;
}

function phoneScene(t, P) {
  ctx.fillStyle = '#05060d'; ctx.fillRect(-200, -200, W + 400, H + 400);
  let g = ctx.createRadialGradient(W / 2, 760, 50, W / 2, 760, 700);
  g.addColorStop(0, 'rgba(70,90,190,0.35)'); g.addColorStop(1, 'rgba(70,90,190,0)');
  ctx.fillStyle = g; ctx.fillRect(-200, -200, W + 400, H + 400);

  const px = 120, py = 330, pw = 480, ph = 860;
  ctx.fillStyle = '#0b0b10'; roundRect(px, py, pw, ph, 54); ctx.fill();
  ctx.strokeStyle = '#2a2b36'; ctx.lineWidth = 4; ctx.stroke();
  const sx = px + 16, sy = py + 16, sw = pw - 32, sh = ph - 32;
  ctx.save(); roundRect(sx, sy, sw, sh, 40); ctx.clip();
  ctx.fillStyle = '#101219'; ctx.fillRect(sx, sy, sw, sh);

  // messaggi (con scorrimento verso l'alto quando la chat si riempie)
  const hy = sy + 70, top = hy + 120, bottom = sy + sh - 120;
  const items = [];
  P.msgs.forEach(m => {
    const k = ramp(t, m.t, m.t + 0.2);
    if (m.sys) { if (k > 0) items.push({ m, k, h: 40 }); return; }
    if (!m.me && t >= m.t - 1.1 && t < m.t) { items.push({ dots: true, k: 1, h: 60 }); return; }
    if (k <= 0) return;
    ctx.font = '400 27px Inter';
    const lines = wrapText(m.text, sw - 140);
    items.push({ m, k, lines, h: 64 + 36 * (lines.length - 1) });
  });
  let total = items.reduce((s, it) => s + (it.h + 22) * it.k, 0);
  const scroll = Math.max(0, total - (bottom - top));
  let y = top - scroll;
  items.forEach(it => {
    if (it.dots) { dots(sx + 30, y, t); y += it.h + 22; return; }
    const { m, k } = it;
    ctx.save(); ctx.globalAlpha = k; ctx.translate(0, (1 - k) * 20);
    if (m.sys) {
      ctx.font = '500 19px Inter';
      const tw = ctx.measureText(m.text).width;
      ctx.fillStyle = '#1e2130'; roundRect(sx + (sw - tw - 40) / 2, y, tw + 40, 40, 20); ctx.fill();
      ctx.fillStyle = '#9aa0bd'; ctx.textAlign = 'center';
      ctx.fillText(m.text, sx + sw / 2, y + 27);
    } else {
      ctx.font = '400 27px Inter';
      const tw = Math.max(...it.lines.map(l => ctx.measureText(l).width));
      const bw = Math.min(tw + 92, sw - 40), bh = it.h;
      const bx = m.me ? sx + sw - 30 - bw : sx + 30;
      ctx.fillStyle = m.me ? '#2f56d6' : (m.red ? mix('#2a2c38', '#5a0e18', ramp(t, m.t + 0.2, m.t + 1.0)) : '#2a2c38');
      roundRect(bx, y, bw, bh, 28); ctx.fill();
      ctx.fillStyle = '#fff'; ctx.textAlign = 'left';
      it.lines.forEach((l, i) => ctx.fillText(l, bx + 20, y + 42 + i * 36));
      ctx.font = '400 15px Inter'; ctx.fillStyle = m.me ? '#b9c7ff' : '#6d7290';
      ctx.fillText(m.ora, bx + bw - 56, y + bh - 12);
    }
    ctx.restore();
    y += (it.h + 22) * k;
  });

  // barra di stato e intestazione (sopra ai messaggi che scorrono)
  ctx.fillStyle = '#101219'; ctx.fillRect(sx, sy, sw, 70);
  ctx.fillStyle = '#000'; roundRect(W / 2 - 60, sy + 12, 120, 30, 15); ctx.fill();
  ctx.fillStyle = '#c8cbe0'; ctx.font = '600 20px Inter'; ctx.textAlign = 'left';
  ctx.fillText(P.status(t), sx + 30, sy + 36);
  ctx.fillStyle = '#171a24'; ctx.fillRect(sx, hy, sw, 100);
  ctx.fillStyle = '#3a3e52'; ctx.beginPath(); ctx.arc(sx + 62, hy + 50, 30, 0, 7); ctx.fill();
  ctx.fillStyle = '#9aa0bd';
  ctx.beginPath(); ctx.arc(sx + 62, hy + 43, 11, 0, 7); ctx.fill();
  ctx.beginPath(); ctx.ellipse(sx + 62, hy + 70, 19, 12, 0, Math.PI, 0); ctx.fill();
  ctx.font = '700 30px Inter'; ctx.fillStyle = '#ff4040'; ctx.shadowColor = '#ff2020'; ctx.shadowBlur = 20;
  ctx.fillText('Yo', sx + 110, hy + 45); ctx.shadowBlur = 0;
  ctx.font = '400 19px Inter'; ctx.fillStyle = '#ff5050';
  ctx.fillText(P.sub ? P.sub(t) : 'tu número · bloqueado', sx + 110, hy + 74);

  // campo di testo
  const iy = sy + sh - 100;
  ctx.fillStyle = '#101219'; ctx.fillRect(sx, iy - 20, sw, 120);
  ctx.fillStyle = '#1b1e2a'; roundRect(sx + 24, iy, sw - 110, 62, 31); ctx.fill();
  ctx.fillStyle = '#3d6cff'; ctx.beginPath(); ctx.arc(sx + sw - 50, iy + 31, 28, 0, 7); ctx.fill();
  ctx.fillStyle = '#fff';
  ctx.beginPath(); ctx.moveTo(sx + sw - 60, iy + 18); ctx.lineTo(sx + sw - 36, iy + 31); ctx.lineTo(sx + sw - 60, iy + 44); ctx.fill();
  const inp = P.input(t);
  ctx.font = '400 28px Inter';
  const col = inp.color === 'red' ? '#ff4a4a' : '#ffffff';
  if (!inp.text) { ctx.fillStyle = '#5c6180'; ctx.fillText('Mensaje', sx + 50, iy + 41); }
  else {
    ctx.fillStyle = col;
    if (inp.color === 'red') { ctx.shadowColor = '#ff1a1a'; ctx.shadowBlur = 10; }
    ctx.fillText(inp.text, sx + 50, iy + 41); ctx.shadowBlur = 0;
  }
  if (inp.cursor && Math.floor(t * 2.5) % 2 === 0) {
    const cx = sx + 50 + (inp.text ? ctx.measureText(inp.text).width : 0) + 3;
    ctx.fillStyle = col; ctx.fillRect(cx, iy + 16, 3, 32);
  }
  g = ctx.createLinearGradient(sx, sy, sx + sw, sy + sh);
  g.addColorStop(0, 'rgba(255,255,255,0.06)'); g.addColorStop(0.4, 'rgba(255,255,255,0)');
  ctx.fillStyle = g; ctx.fillRect(sx, sy, sw, sh);
  ctx.restore();
}

function dots(x, y, t) {
  ctx.fillStyle = '#2a2c38'; roundRect(x, y, 110, 60, 28); ctx.fill();
  for (let i = 0; i < 3; i++) {
    const a = 0.35 + 0.65 * Math.max(0, Math.sin(t * 7 - i * 0.9));
    ctx.fillStyle = `rgba(200,205,230,${a})`;
    ctx.beginPath(); ctx.arc(x + 32 + i * 23, y + 30, 7, 0, 7); ctx.fill();
  }
}

// Messaggi della Parte 1 (restano nella chat)
const MSGS_P1 = [
  { t: -9, text: '¿Estás despierto?', ora: '03:12' },
  { t: -8, text: 'Has bloqueado a este contacto', sys: true },
  { t: -7, text: 'No puedes bloquearme.', ora: '03:13' },
  { t: -6, text: 'No mires el armario.', ora: '03:13' },
  { t: -5, text: 'Demasiado tarde.', ora: '03:14', red: true },
];

// ---------- mano (stessa pelle del protagonista) ----------
// x,y = centro del palmo; la mano punta verso destra; il polso sfuma a sinistra nel buio
function hand(x, y, s, curl, color = '#c4c8dc') {
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
  const dark = 'rgba(20,22,40,0.35)';
  // avambraccio che sfuma nel buio
  let g = ctx.createLinearGradient(-230, 0, -40, 0);
  g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, color);
  ctx.fillStyle = g;
  ctx.beginPath(); ctx.moveTo(-230, -22); ctx.lineTo(-40, -28); ctx.lineTo(-40, 28); ctx.lineTo(-230, 24); ctx.closePath(); ctx.fill();
  // palmo
  ctx.fillStyle = color;
  ctx.beginPath(); ctx.roundRect(-50, -32, 64, 64, 18); ctx.fill();
  // dita: due falangi, la seconda si piega con "curl"
  [[-23, 66], [-8, 76], [7, 72], [21, 58]].forEach(([fy, len], i) => {
    const c = curl * (0.85 + 0.08 * i);
    ctx.save(); ctx.translate(8, fy);
    const a = len * 0.55, b = len * 0.45;
    ctx.fillStyle = color;
    ctx.beginPath(); ctx.roundRect(-4, -6.5, a + 6, 13, 6.5); ctx.fill();
    ctx.translate(a, 0); ctx.rotate(c * 1.35);
    ctx.beginPath(); ctx.roundRect(-5, -6, b + 3, 12, 6); ctx.fill();
    ctx.fillStyle = 'rgba(255,240,240,0.35)';
    ctx.beginPath(); ctx.ellipse(b - 4, -2, 3.5, 3, 0, 0, Math.PI * 2); ctx.fill();   // unghia
    ctx.restore();
    ctx.strokeStyle = dark; ctx.lineWidth = 1.5;
    ctx.beginPath(); ctx.moveTo(8 + a - 2, fy - 5); ctx.lineTo(8 + a - 2, fy + 5); ctx.stroke(); // nocca
  });
  // pollice
  ctx.save(); ctx.translate(-22, -26); ctx.rotate(-0.75 + curl * 0.35);
  ctx.fillStyle = color; ctx.beginPath(); ctx.roundRect(0, -7, 44, 14, 7); ctx.fill(); ctx.restore();
  ctx.restore();
}

// ---------- armadio ----------
// o = { open 0..1, lit 0..1 (luce calda accesa), clothes (interno illuminato visibile), eyes 0..1, eyesY, eyesGap, hand 0..1, curl }
const GAP_X = 360;
function wardrobe(t, o) {
  const lit = o.lit || 0;
  let g = ctx.createLinearGradient(0, 0, 0, H);
  g.addColorStop(0, mix('#141a3d', '#4a3a2c', lit)); g.addColorStop(1, mix('#090c22', '#241a12', lit));
  ctx.fillStyle = g; ctx.fillRect(-200, -200, W + 400, H + 400);
  ctx.fillStyle = mix('#070912', '#1a120c', lit); ctx.fillRect(-200, 1120, W + 400, 400);

  const x0 = 120, x1 = 600, y0 = 250, y1 = 1130, mid = GAP_X;
  g = ctx.createLinearGradient(x0, 0, x1, 0);
  g.addColorStop(0, '#3a2129'); g.addColorStop(1, '#25141b');
  ctx.fillStyle = g; ctx.fillRect(x0 - 20, y0 - 40, x1 - x0 + 40, y1 - y0 + 40);
  ctx.fillStyle = '#4a2a33'; ctx.fillRect(x0 - 30, y0 - 60, x1 - x0 + 60, 30);
  ctx.fillStyle = '#4a2730'; ctx.fillRect(x0, y0, mid - x0 - 4, y1 - y0);
  ctx.strokeStyle = '#2b151c'; ctx.lineWidth = 6;
  ctx.strokeRect(x0 + 24, y0 + 30, mid - x0 - 52, 360);
  ctx.strokeRect(x0 + 24, y0 + 420, mid - x0 - 52, 420);

  const open = o.open, gap = open * 200;
  // interno: buio, oppure illuminato con i vestiti
  ctx.fillStyle = mix('#010103', '#2a1d16', o.clothes ? lit : 0); ctx.fillRect(mid, y0, gap + 8, y1 - y0);
  if (o.clothes && lit > 0.05) {
    ctx.save(); ctx.beginPath(); ctx.rect(mid, y0, gap + 8, y1 - y0); ctx.clip();
    ctx.globalAlpha = lit;
    ctx.fillStyle = '#6b5a4a'; ctx.fillRect(mid, y0 + 70, gap + 8, 8);   // barra
    [['#3c4a7a', 10], ['#7a2a36', 70], ['#4a5a3a', 130]].forEach(([c, dx]) => {
      ctx.fillStyle = c;
      ctx.beginPath(); ctx.moveTo(mid + dx, y0 + 90); ctx.lineTo(mid + dx + 70, y0 + 90);
      ctx.lineTo(mid + dx + 85, y0 + 420); ctx.lineTo(mid + dx - 15, y0 + 420); ctx.closePath(); ctx.fill();
    });
    ctx.restore();
  }
  if ((o.eyes || 0) > 0) eyesSquint(mid + gap / 2 + 4, o.eyesY || 560, o.eyesGap || 16, o.eyes, t);

  const lx = mid + gap;
  ctx.fillStyle = '#55303a';
  ctx.beginPath();
  ctx.moveTo(lx, y0 - open * 30); ctx.lineTo(x1, y0); ctx.lineTo(x1, y1); ctx.lineTo(lx, y1 + open * 30);
  ctx.closePath(); ctx.fill();
  ctx.strokeStyle = '#2b151c'; ctx.lineWidth = 6;
  ctx.beginPath();
  ctx.moveTo(lx + 24, y0 + 30 - open * 22); ctx.lineTo(x1 - 24, y0 + 30); ctx.lineTo(x1 - 24, y0 + 390); ctx.lineTo(lx + 24, y0 + 390 - open * 8); ctx.closePath(); ctx.stroke();
  ctx.fillStyle = '#c9a56a';
  ctx.beginPath(); ctx.arc(mid - 22, 700, 9, 0, 7); ctx.fill();
  ctx.beginPath(); ctx.arc(lx + 22, 700, 9, 0, 7); ctx.fill();

  // mano che esce dal buio e afferra il bordo dell'anta
  if ((o.hand || 0) > 0) {
    ctx.save(); ctx.beginPath(); ctx.rect(mid, 0, W, H); ctx.clip();
    hand(lx - 60 + 50 * o.hand, 640, 1.0, o.curl ?? 0.7, '#8f94ad');
    ctx.restore();
  }

  ctx.save(); ctx.globalCompositeOperation = 'lighter';
  if (lit > 0) {
    g = ctx.createRadialGradient(W / 2, 0, 20, W / 2, 0, 1100);
    g.addColorStop(0, `rgba(255,170,80,${0.4 * lit})`); g.addColorStop(1, 'rgba(255,170,80,0)');
    ctx.fillStyle = g; ctx.fillRect(-200, -200, W + 400, H + 400);
  }
  if (lit < 1) {
    g = ctx.createLinearGradient(0, 0, W, H);
    g.addColorStop(0, `rgba(90,110,200,${0.14 * (1 - lit)})`); g.addColorStop(1, 'rgba(90,110,200,0)');
    ctx.fillStyle = g;
    ctx.beginPath(); ctx.moveTo(-50, 200); ctx.lineTo(180, 200); ctx.lineTo(520, H); ctx.lineTo(200, H); ctx.closePath(); ctx.fill();
  }
  ctx.restore();
}

function eyesSquint(x, y, gap, a, t) {
  ctx.save();
  ctx.translate(x, y); ctx.scale(1, Math.max(0.05, a)); ctx.translate(-x, -y);
  eyes(x, y, gap, Math.min(1, a * 1.2), t);
  ctx.restore();
}

// ---------- stanza con lampadina ----------
function bulb(x, y, on, s = 1) {
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
  ctx.strokeStyle = '#05060c'; ctx.lineWidth = 4;
  ctx.beginPath(); ctx.moveTo(0, -400); ctx.lineTo(0, -40); ctx.stroke();
  ctx.fillStyle = '#2a2a30'; ctx.fillRect(-14, -42, 28, 26);
  if (on > 0) {
    ctx.save(); ctx.globalCompositeOperation = 'lighter';
    const g = ctx.createRadialGradient(0, 10, 5, 0, 10, 380);
    g.addColorStop(0, `rgba(255,200,120,${0.75 * on})`); g.addColorStop(1, 'rgba(255,170,80,0)');
    ctx.fillStyle = g; ctx.fillRect(-400, -390, 800, 800);
    ctx.restore();
  }
  ctx.fillStyle = on > 0 ? mix('#3a3a44', '#fff2cc', on) : '#3a3a44';
  ctx.beginPath(); ctx.ellipse(0, 12, 24, 30, 0, 0, Math.PI * 2); ctx.fill();
  ctx.strokeStyle = on > 0 ? mix('#55555f', '#ff9a30', on) : '#55555f'; ctx.lineWidth = 2;
  ctx.beginPath(); ctx.moveTo(-6, -6); ctx.lineTo(-6, 6); ctx.arc(0, 6, 6, Math.PI, 0, true); ctx.lineTo(6, -6); ctx.stroke();
  ctx.restore();
}

// stanza illuminata (lit 0..1) con lampadina al soffitto
function litRoom(t, lit) {
  room(t);
  bed(t);
  if (lit > 0) {
    ctx.save();
    ctx.globalCompositeOperation = 'soft-light';
    ctx.fillStyle = `rgba(255,170,90,${0.9 * lit})`; ctx.fillRect(-200, -200, W + 400, H + 400);
    ctx.globalCompositeOperation = 'lighter';
    ctx.fillStyle = `rgba(90,55,25,${0.35 * lit})`; ctx.fillRect(-200, -200, W + 400, H + 400);
    ctx.restore();
  }
  bulb(560, 130, lit);
}

// sagoma scura in piedi (con occhi)
function figure(x, top, a, t, eyeA = 1) {
  if (a <= 0) return;
  ctx.save(); ctx.globalAlpha = a;
  ctx.shadowColor = 'rgba(0,0,0,0.9)'; ctx.shadowBlur = 30; ctx.fillStyle = '#04050b';
  ctx.beginPath(); ctx.ellipse(x, top + 60, 48, 62, 0, 0, Math.PI * 2); ctx.fill();
  ctx.beginPath();
  ctx.moveTo(x - 40, top + 110); ctx.quadraticCurveTo(x - 110, top + 200, x - 95, 1000);
  ctx.lineTo(x + 105, 1000); ctx.quadraticCurveTo(x + 115, top + 200, x + 40, top + 110); ctx.fill();
  ctx.shadowBlur = 0;
  if (eyeA > 0) eyes(x, top + 55, 15, eyeA, t);
  ctx.restore();
}

// ---------- titolo "Parte 2" ----------
function titleCard(l, part, letter, choice) {
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1;
  ctx.fillStyle = '#000'; ctx.fillRect(0, 0, W, H);
  ctx.textAlign = 'center';
  let k = ease(ramp(l, 0.1, 0.5));
  ctx.globalAlpha = k * 0.6; ctx.fillStyle = '#fff'; ctx.font = '600 26px Inter';
  ctx.fillText('L O   Q U E   E L I G E S', W / 2, 420);
  ctx.globalAlpha = k; ctx.font = '900 110px Inter'; ctx.fillText(part, W / 2, 560 + (1 - k) * 15);
  k = ease(ramp(l, 0.6, 1.0));
  ctx.globalAlpha = k;
  ctx.font = '400 32px Inter'; ctx.fillStyle = 'rgba(255,255,255,0.75)';
  ctx.fillText('Ganó la', W / 2 - 40, 700);
  ctx.fillStyle = '#d4202f'; ctx.beginPath(); ctx.arc(W / 2 + 60, 689, 30, 0, 7); ctx.fill();
  ctx.fillStyle = '#fff'; ctx.font = '800 34px Inter'; ctx.fillText(letter, W / 2 + 60, 701);
  ctx.font = '600 38px Inter'; ctx.fillText(choice, W / 2, 780);
  ctx.globalAlpha = 1; ctx.textAlign = 'left';
}

// ---------- scelte finali ----------
function choiceScene(l, choices, footer) {
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1;
  ctx.fillStyle = '#000'; ctx.fillRect(0, 0, W, H);
  const ea = ease(ramp(l, 0.2, 1.0)) * 0.55;
  if (ea > 0) { ctx.save(); ctx.globalAlpha = ea; eyes(W / 2, 250, 14, 1, l + 30); ctx.restore(); }
  ctx.textAlign = 'center'; ctx.textBaseline = 'alphabetic';
  let k = ease(ramp(l, 0.3, 0.8));
  ctx.globalAlpha = k; ctx.fillStyle = '#fff'; ctx.font = '800 70px Inter';
  ctx.shadowColor = 'rgba(255,30,30,0.6)'; ctx.shadowBlur = 25;
  ctx.fillText('¿Qué haces?', W / 2, 440 + (1 - k) * 20);
  ctx.shadowBlur = 0;
  choices.forEach((c, i) => {
    const a = ease(ramp(l, 0.9 + i * 0.35, 1.4 + i * 0.35));
    if (a <= 0) return;
    const y = 540 + i * 170, x = 70, w = W - 140, h = 130;
    const pulse = 0.5 + 0.5 * Math.sin(l * 3 + i * Math.PI);
    ctx.save(); ctx.globalAlpha = a; ctx.translate((1 - a) * (i ? 60 : -60), 0);
    ctx.fillStyle = '#111218'; roundRect(x, y, w, h, 28); ctx.fill();
    ctx.strokeStyle = `rgba(255,50,50,${0.35 + 0.4 * pulse})`; ctx.lineWidth = 3; ctx.stroke();
    ctx.fillStyle = '#d4202f'; ctx.beginPath(); ctx.arc(x + 70, y + h / 2, 40, 0, 7); ctx.fill();
    ctx.fillStyle = '#fff'; ctx.font = '800 44px Inter'; ctx.textAlign = 'center';
    ctx.fillText(c.k, x + 70, y + h / 2 + 16);
    ctx.textAlign = 'left'; ctx.font = '600 34px Inter';
    ctx.fillText(c.text, x + 135, y + h / 2 + 12);
    ctx.restore();
  });
  k = ease(ramp(l, 2.0, 2.5));
  ctx.globalAlpha = k;
  const parts = [['Escribe ', false], ['A', true], [' o ', false], ['B', true], [' en los comentarios', false]];
  const font = b => (b ? '800 ' : '400 ') + '32px Inter';
  let tot = 0; parts.forEach(([s, b]) => { ctx.font = font(b); tot += ctx.measureText(s).width; });
  let x = (W - tot) / 2; ctx.textAlign = 'left';
  parts.forEach(([s, b]) => {
    ctx.font = font(b); ctx.fillStyle = b ? '#ff4040' : 'rgba(255,255,255,0.8)';
    ctx.fillText(s, x, 960); x += ctx.measureText(s).width;
  });
  ctx.textAlign = 'center'; ctx.font = '400 26px Inter'; ctx.fillStyle = 'rgba(255,255,255,0.5)';
  ctx.fillText(footer, W / 2, 1010);
  ctx.globalAlpha = 1; ctx.textAlign = 'left';
  const fin = 1 - ramp(l, 0, 0.4);
  if (fin > 0) { ctx.globalAlpha = fin; ctx.fillStyle = '#000'; ctx.fillRect(0, 0, W, H); ctx.globalAlpha = 1; }
}

function glitch(k) {
  for (let i = 0; i < 14; i++) {
    const y = Math.random() * H, h = 10 + Math.random() * 70;
    const dx = (Math.random() - 0.5) * 120 * k;
    ctx.drawImage(cv, 0, y, W, h, dx, y, W, h);
  }
  ctx.globalCompositeOperation = 'lighter';
  ctx.fillStyle = `rgba(255,0,30,${0.25 * k})`; ctx.fillRect(0, 0, W, H);
  ctx.globalCompositeOperation = 'source-over';
}

// Regia generica: SHOTS = [[inizio, fine, disegna(t, l, len) , camera(t,l,len)->{zoom,fx,fy,shake}, opzioni]]
function direct(t, SHOTS, SUBS, extra) {
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
  ctx.fillStyle = '#000'; ctx.fillRect(0, 0, W, H);
  let i = SHOTS.findIndex(s => t >= s[0] && t < s[1]);
  if (i < 0) i = SHOTS.length - 1;
  const [s0, s1, draw, cam, opt = {}] = SHOTS[i];
  const l = t - s0, len = s1 - s0;
  const c = Object.assign({ zoom: 1, fx: W / 2, fy: H / 2, shake: 0 }, cam ? cam(t, l, len) : {});
  if (!opt.screen) {
    ctx.save();
    ctx.translate(W / 2 + (Math.random() - 0.5) * c.shake, H / 2 + (Math.random() - 0.5) * c.shake);
    ctx.scale(c.zoom, c.zoom); ctx.translate(-c.fx, -c.fy);
    draw(t, l, len);
    ctx.restore();
    vignette(opt.vig ?? 0.85);
    if (opt.label) {
      ctx.save(); ctx.globalAlpha = ramp(l, 0.2, 0.6) * (1 - ramp(l, len - 0.6, len - 0.1));
      ctx.font = '600 24px Inter'; ctx.fillStyle = 'rgba(255,210,160,0.85)';
      ctx.fillText(opt.label, 40, 1210); ctx.restore();
    }
    if (!opt.noFade) {
      const fade = Math.min(opt.noIn ? 1 : ramp(l, 0, 0.25), opt.noOut ? 1 : ramp(s1 - t, 0, 0.2));
      if (fade < 1) { ctx.globalAlpha = 1 - fade; ctx.fillStyle = '#000'; ctx.fillRect(0, 0, W, H); ctx.globalAlpha = 1; }
    }
    if (extra) extra(t);
    subtitles(t, SUBS, opt.subY ?? 220);
  } else {
    draw(t, l, len);
  }
  grain();
}
