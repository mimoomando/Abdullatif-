// صورة القناة وغلافها من شخصيات الحلقة 1
// الاستخدام: node youtube/channel/branding.js
const { chromium } = require('playwright');
const { execFileSync } = require('child_process');
const path = require('path');
const dir = __dirname, ep = path.join(dir, '..', 'ep01');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
  p.on('pageerror', e => console.error(e.message));
  await p.goto('file://' + path.join(ep, 'episode.html'));
  await p.evaluate(() => fontsReady());
  const shot = f => p.locator('#c').screenshot({ path: f, type: 'png' });
  // الغلاف: 16:9، والمنطقة الآمنة (تظهر على الهاتف) في الوسط
  await p.evaluate(() => {
    const t = 150; ctx.setTransform(1,0,0,1,0,0); ctx.globalAlpha = 1;
    bg('#06031a', '#2a0e4a'); stars(t, 1); nebula(130, 0.8);
    drawGalaxy(GAL[0], 1650, 250, 700, 0.6, 0.7); drawGalaxy(GAL[1], 260, 820, 420, 1.2, 0.6);
    kid(600, 820, 'mona', t, { s: 0.75, look: [6, -2] });
    kid(1320, 820, 'mohammed', t, { s: 0.75, look: [-6, -2] });
    nuri(1500, 450, 0.42, 4, false, 1);
    nuri(420, 450, 0.26, 4, false, 1, { c1: '#d9f5ff', c2: '#7fd3ff', c3: '#2b8fd1', ph: 1.3 });
    txt('Mando', 960, 470, 170, '700 DejaVu Sans', '#ffd54f', { stroke: 22, sc: '#14072e' });
    txt('حكايات الكون والأنبياء', 960, 615, 70, 'Lalezar', '#ffffff', { stroke: 14, sc: '#14072e' });
  });
  await shot(path.join(dir, 'banner_raw.png'));
  // صورة القناة: مربّع في الوسط
  await p.evaluate(() => {
    const t = 150; ctx.setTransform(1,0,0,1,0,0); ctx.globalAlpha = 1;
    bg('#1a0b45', '#4a1d7a'); stars(t, 1); nebula(130, 0.6);
    nuri(960, 520, 1.35, 4, false, 1);
    nuri(1250, 330, 0.5, 4, false, 1, { c1: '#d9f5ff', c2: '#7fd3ff', c3: '#2b8fd1', ph: 1.3 });
  });
  await shot(path.join(dir, 'avatar_raw.png'));
  await b.close();
  execFileSync('ffmpeg', ['-v', 'error', '-y', '-i', path.join(dir, 'banner_raw.png'), '-vf', 'scale=2560:1440:flags=lanczos', path.join(dir, 'banner_2560x1440.png')]);
  execFileSync('ffmpeg', ['-v', 'error', '-y', '-i', path.join(dir, 'avatar_raw.png'), '-vf', 'crop=1000:1000:460:40,scale=800:800:flags=lanczos', path.join(dir, 'avatar_800.png')]);
})();
