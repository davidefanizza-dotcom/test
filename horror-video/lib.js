// Elementi condivisi tra le storie (stile: vettoriale piatto, blu notte + rosso)
const W = 720, H = 1280;
const cv = document.getElementById('c');
const ctx = cv.getContext('2d');
const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const lerp = (a, b, k) => a + (b - a) * k;
const ease = k => k < 0.5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2;
const ramp = (t, a, b) => clamp((t - a) / (b - a));

const noise = document.createElement('canvas');
noise.width = 256; noise.height = 256;
{
  const n = noise.getContext('2d'), d = n.createImageData(256, 256);
  for (let i = 0; i < d.data.length; i += 4) {
    const v = Math.random() * 255;
    d.data[i] = d.data[i + 1] = d.data[i + 2] = v; d.data[i + 3] = 18;
  }
  n.putImageData(d, 0, 0);
}
function grain() {
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1;
  ctx.fillStyle = ctx.createPattern(noise, 'repeat');
  ctx.save(); ctx.translate(Math.random() * 256, Math.random() * 256);
  ctx.fillRect(-256, -256, W + 512, H + 512); ctx.restore();
}

// Sottotitoli: [{t, end, text:'parola *grassetto ...'}]
function subtitles(t, subs, y0 = 220) {
  const cur = subs.find(s => t >= s.t && t < s.end);
  if (!cur) return;
  const words = cur.text.split(' ').map(w => ({ bold: w[0] === '*', s: w.replace('*', '') }));
  const per = Math.min(0.3, ((cur.end - cur.t) * 0.7) / words.length);
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.textBaseline = 'alphabetic';
  const fs = 40, sp = 12, maxW = 600;
  const fontFor = w => (w.bold ? '700 ' : '400 ') + fs + 'px Inter';
  const lines = [[]]; let lw = 0;
  words.forEach(w => {
    ctx.font = fontFor(w); const ww = ctx.measureText(w.s).width;
    if (lw + ww > maxW && lines[lines.length - 1].length) { lines.push([]); lw = 0; }
    lines[lines.length - 1].push({ ...w, ww }); lw += ww + sp;
  });
  let idx = 0;
  lines.forEach((line, li) => {
    const total = line.reduce((s, w) => s + w.ww, 0) + sp * (line.length - 1);
    let x = (W - total) / 2; const y = y0 + li * 54;
    line.forEach(w => {
      const k = ramp(t, cur.t + idx * per, cur.t + idx * per + 0.15);
      ctx.font = fontFor(w); ctx.globalAlpha = k * (w.bold ? 1 : 0.72);
      ctx.fillStyle = '#fff'; ctx.shadowColor = 'rgba(0,0,0,0.85)'; ctx.shadowBlur = 12;
      ctx.fillText(w.s, x, y + (1 - k) * 8);
      x += w.ww + sp; idx++;
    });
  });
  ctx.restore();
}

function room(t) {
  // parete
  let g = ctx.createLinearGradient(0, 0, 0, H);
  g.addColorStop(0, '#141a3d'); g.addColorStop(1, '#0a0e26');
  ctx.fillStyle = g; ctx.fillRect(-200, -200, W + 400, H + 400);

  // finestra
  const wx = 70, wy = 300, ww = 380, wh = 430;
  g = ctx.createLinearGradient(0, wy, 0, wy + wh);
  g.addColorStop(0, '#2d3f86'); g.addColorStop(1, '#1a2558');
  ctx.fillStyle = g; ctx.fillRect(wx, wy, ww, wh);
  // stelle
  ctx.fillStyle = 'rgba(255,255,255,0.7)';
  [[120,340],[300,360],[400,420],[160,470],[260,330],[420,520]].forEach(([x,y],i)=>{
    const tw = 0.5 + 0.5 * Math.sin(t * 3 + i * 1.7);
    ctx.globalAlpha = 0.3 + 0.6 * tw;
    ctx.fillRect(x, y, 3, 3);
  });
  ctx.globalAlpha = 1;
  // luna con alone
  g = ctx.createRadialGradient(170, 420, 20, 170, 420, 150);
  g.addColorStop(0, 'rgba(230,228,200,0.55)'); g.addColorStop(1, 'rgba(230,228,200,0)');
  ctx.fillStyle = g; ctx.fillRect(wx, wy, ww, wh);
  ctx.fillStyle = '#e9e6cf';
  ctx.beginPath(); ctx.arc(170, 420, 55, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = 'rgba(180,176,150,0.5)';
  ctx.beginPath(); ctx.arc(150, 405, 12, 0, 7); ctx.fill();
  ctx.beginPath(); ctx.arc(190, 440, 8, 0, 7); ctx.fill();
  // rami
  ctx.save();
  ctx.beginPath(); ctx.rect(wx, wy, ww, wh); ctx.clip();
  ctx.strokeStyle = '#0b0f24'; ctx.lineCap = 'round';
  const sway = Math.sin(t * 0.8) * 4;
  function branch(x, y, a, len, w, d) {
    if (d === 0) return;
    const x2 = x + Math.cos(a) * len, y2 = y + Math.sin(a) * len;
    ctx.lineWidth = w; ctx.beginPath(); ctx.moveTo(x, y);
    ctx.quadraticCurveTo((x + x2) / 2 + sway, (y + y2) / 2, x2 + sway, y2); ctx.stroke();
    branch(x2, y2, a - 0.45, len * 0.7, w * 0.65, d - 1);
    branch(x2, y2, a + 0.35, len * 0.65, w * 0.65, d - 1);
  }
  branch(wx + ww + 10, wy + wh - 40, -2.6, 120, 14, 5);
  ctx.restore();
  // telaio
  ctx.strokeStyle = '#0c1130'; ctx.lineWidth = 14;
  ctx.strokeRect(wx, wy, ww, wh);
  ctx.lineWidth = 8;
  ctx.beginPath(); ctx.moveTo(wx + ww / 2, wy); ctx.lineTo(wx + ww / 2, wy + wh);
  ctx.moveTo(wx, wy + wh / 2); ctx.lineTo(wx + ww, wy + wh / 2); ctx.stroke();

  // fascio di luce lunare
  ctx.save();
  ctx.globalCompositeOperation = 'lighter';
  g = ctx.createLinearGradient(wx, wy, wx + 300, H);
  g.addColorStop(0, 'rgba(90,110,200,0.16)'); g.addColorStop(1, 'rgba(90,110,200,0)');
  ctx.fillStyle = g;
  ctx.beginPath(); ctx.moveTo(wx, wy); ctx.lineTo(wx + ww, wy);
  ctx.lineTo(wx + ww + 260, H); ctx.lineTo(wx + 100, H); ctx.closePath(); ctx.fill();
  ctx.restore();

  // tenda
  const cx = wx + ww + 10;
  g = ctx.createLinearGradient(cx, 0, cx + 110, 0);
  g.addColorStop(0, '#9a1b36'); g.addColorStop(0.5, '#6e1026'); g.addColorStop(1, '#8a1730');
  ctx.fillStyle = g;
  const cs = Math.sin(t * 1.1) * 6;
  ctx.beginPath(); ctx.moveTo(cx, 250); ctx.lineTo(cx + 110, 250);
  ctx.quadraticCurveTo(cx + 120 + cs, 600, cx + 105, 900);
  ctx.lineTo(cx - 5 + cs, 900); ctx.quadraticCurveTo(cx - 10, 600, cx, 250); ctx.fill();

  // pavimento
  ctx.fillStyle = '#070912'; ctx.fillRect(-200, 980, W + 400, 600);
}
function eyes(x, y, gap, a, t) {
  const flick = 0.85 + 0.15 * Math.sin(t * 23);
  ctx.save();
  ctx.globalAlpha *= a * flick;
  ctx.globalCompositeOperation = 'lighter';
  const g = ctx.createRadialGradient(x, y, 0, x, y, gap * 4);
  g.addColorStop(0, 'rgba(255,40,40,0.55)'); g.addColorStop(1, 'rgba(255,40,40,0)');
  ctx.fillStyle = g; ctx.fillRect(x - gap * 5, y - gap * 5, gap * 10, gap * 10);
  ctx.fillStyle = '#ff3b3b';
  ctx.shadowColor = '#ff1a1a'; ctx.shadowBlur = gap;
  [-1, 1].forEach(s => {
    ctx.beginPath(); ctx.ellipse(x + s * gap, y, gap * 0.55, gap * 0.28, 0, 0, Math.PI * 2); ctx.fill();
  });
  ctx.fillStyle = '#fff2f2';
  [-1, 1].forEach(s => {
    ctx.beginPath(); ctx.ellipse(x + s * gap, y, gap * 0.22, gap * 0.12, 0, 0, Math.PI * 2); ctx.fill();
  });
  ctx.restore();
}

function bed(t) {
  const breath = Math.sin(t * 2.2) * 4;
  // testiera
  ctx.fillStyle = '#1a0d14'; ctx.fillRect(40, 760, 26, 240);
  ctx.fillRect(670, 820, 22, 180);
  // materasso
  ctx.fillStyle = '#c9ccdd'; roundRect(50, 870, 630, 60, 18); ctx.fill();
  ctx.fillStyle = '#2a1520'; ctx.fillRect(50, 925, 640, 40);
  // cuscino
  ctx.fillStyle = '#dfe2ef';
  ctx.beginPath(); ctx.ellipse(150, 855, 105, 40, -0.05, 0, Math.PI * 2); ctx.fill();
  // testa
  ctx.fillStyle = '#cfd3e6';
  ctx.beginPath(); ctx.ellipse(160, 815, 55, 50, 0, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = '#20263f';
  ctx.beginPath(); ctx.ellipse(128, 790, 50, 34, -0.5, Math.PI, Math.PI * 2.1); ctx.fill();
  // occhio aperto che guarda di lato (si muove quando "ti giri")
  const look = window.LOOK ? window.LOOK(t) : 0;
  ctx.fillStyle = '#fff';
  ctx.beginPath(); ctx.ellipse(185, 812, 11, 7, 0, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = '#1b1b25';
  ctx.beginPath(); ctx.arc(181 + look * 8, 812, 4, 0, 7); ctx.fill();
  // coperta
  const g = ctx.createLinearGradient(0, 820, 0, 930);
  g.addColorStop(0, '#b0233d'); g.addColorStop(1, '#7c1529');
  ctx.fillStyle = g;
  ctx.beginPath();
  ctx.moveTo(205, 930); ctx.lineTo(205, 850 - breath * 0.4);
  ctx.quadraticCurveTo(320, 790 - breath, 440, 825);
  ctx.quadraticCurveTo(560, 800 - breath * 0.5, 690, 850);
  ctx.lineTo(690, 930); ctx.closePath(); ctx.fill();
  // risvolto
  ctx.fillStyle = '#5462a8';
  ctx.beginPath(); ctx.moveTo(205, 852 - breath * 0.4);
  ctx.quadraticCurveTo(260, 818 - breath, 330, 808 - breath);
  ctx.lineTo(338, 828 - breath); ctx.quadraticCurveTo(265, 840 - breath, 210, 880); ctx.fill();
  // mano
  ctx.fillStyle = '#cfd3e6';
  ctx.beginPath(); ctx.ellipse(355, 830 - breath, 30, 13, -0.2, 0, Math.PI * 2); ctx.fill();
}

function roundRect(x, y, w, h, r) {
  ctx.beginPath(); ctx.moveTo(x + r, y); ctx.arcTo(x + w, y, x + w, y + h, r);
  ctx.arcTo(x + w, y + h, x, y + h, r); ctx.arcTo(x, y + h, x, y, r); ctx.arcTo(x, y, x + w, y, r);
  ctx.closePath();
}

function clock(t, text, a) {
  ctx.save(); ctx.globalAlpha = a;
  ctx.fillStyle = '#000'; ctx.fillRect(0, 0, W, H);
  // scocca
  ctx.fillStyle = '#0d0d10'; roundRect(110, 560, 500, 210, 26); ctx.fill();
  ctx.strokeStyle = '#1c1c22'; ctx.lineWidth = 4; ctx.stroke();
  ctx.font = '700 150px "JetBrains Mono"'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  // segmenti spenti
  ctx.fillStyle = 'rgba(255,40,40,0.07)'; ctx.fillText('8:88', W / 2, 668);
  const flick = 0.9 + 0.1 * Math.sin(t * 40);
  ctx.globalAlpha = a * flick;
  ctx.shadowColor = '#ff1e1e'; ctx.shadowBlur = 35; ctx.fillStyle = '#ff3030';
  ctx.fillText(text, W / 2, 668);
  ctx.shadowBlur = 0;
  // riflesso sul comodino
  ctx.globalAlpha = a * 0.18;
  ctx.save(); ctx.translate(0, 668 * 2 + 300); ctx.scale(1, -1);
  ctx.fillText(text, W / 2, 668); ctx.restore();
  ctx.restore();
}
function vignette(strength) {
  const g = ctx.createRadialGradient(W / 2, H / 2, 250, W / 2, H / 2, 820);
  g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, `rgba(0,0,0,${strength})`);
  ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
}

