// Uso: [SFX=effetti.wav] node render.js scena.html uscita.mp4 [voce.wav]
const { chromium } = require('playwright');
const { execFileSync, spawn } = require('child_process');
const path = require('path');

const FPS = 30;
const sceneFile = process.argv[2] || 'scene.html';
const outName = process.argv[3] || 'output.mp4';
const voice = process.argv[4];

(async () => {
  const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }); // WebGL per le scene 3D
  const page = await browser.newPage({ viewport: { width: 720, height: 1280 } });
  await page.goto('file://' + path.join(__dirname, sceneFile));
  await page.evaluate(() => document.fonts.ready);
  await page.waitForFunction(() => window.READY !== false);
  const duration = await page.evaluate(() => window.DURATION);
  const frames = Math.round(duration * FPS);

  const silent = path.join(__dirname, outName + '.muto.mp4');
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(FPS),
    '-i', '-', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '24', '-preset', 'slow', silent]);

  for (let i = 0; i < frames; i++) {
    await page.evaluate(t => window.render(t), i / FPS);
    const buf = await page.locator('#c').screenshot({ type: 'jpeg', quality: 92 });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
  }
  ff.stdin.end();
  await new Promise(r => ff.on('close', r));
  await browser.close();

  // audio: ronzio cupo + respiro di rumore, più la voce se presente
  const out = path.join(__dirname, outName);
  const args = ['-y', '-loglevel', 'error', '-i', silent,
    '-f', 'lavfi', '-i', `sine=f=48:d=${duration},volume=0.25`,
    '-f', 'lavfi', '-i', `anoisesrc=c=brown:a=0.12:d=${duration},lowpass=f=400`];
  let mix = '[1][2]amix=inputs=2:normalize=0,afade=t=out:st=' + (duration - 0.8) + ':d=0.8[bg]';
  // effetti sonori (generati con: python3 sfx.py file.wav) -> SFX=file.wav node render.js ...
  let n = 3;
  if (process.env.SFX) {
    args.push('-i', process.env.SFX);
    mix += `;[bg][${n++}]amix=inputs=2:normalize=0:duration=first[bg2]`;
  } else mix += ';[bg]anull[bg2]';
  if (voice) {
    // la voce abbassa automaticamente musica ed effetti mentre parla
    args.push('-i', voice);
    mix += `;[${n}]aresample=44100,asplit[v1][v2];[bg2][v1]sidechaincompress=threshold=0.02:ratio=5:attack=15:release=350[duck]` +
      ';[duck][v2]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.95[a]';
  } else mix += ';[bg2]alimiter=limit=0.95[a]';
  args.push('-filter_complex', mix, '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-shortest', out);
  execFileSync('ffmpeg', args);
  require('fs').unlinkSync(silent);
  console.log('OK ->', out);
})();
