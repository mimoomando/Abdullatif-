// تصيير حلقة إلى فيديو MP4
// الاستخدام:
//   node youtube/render.js ep01                → الحلقة كاملة
//   node youtube/render.js ep01 --frames 20,75,150   → صور معاينة فقط
//   node youtube/render.js ep01 --thumb          → الصورة المصغّرة
//   node youtube/render.js ep01 --audio voice.mp3 → دمج تسجيلك الصوتي
//   node youtube/render.js ep01 --speech         → speech.json فقط
//   node youtube/render.js ep01 --remux          → إعادة دمج الصوت فقط دون إعادة رسم الصور
const { chromium } = require('playwright');
const { execFileSync } = require('child_process');
const fs = require('fs');
const path = require('path');

const ep = process.argv[2] || 'ep01';
const args = process.argv.slice(3);
const opt = n => { const i = args.indexOf(n); return i < 0 ? null : (args[i + 1] ?? true); };
const FPS = 24, WORKERS = 4;
const dir = path.join(__dirname, ep);
const out = path.join(dir, 'out');
fs.mkdirSync(out, { recursive: true });
const url = 'file://' + path.join(dir, 'episode.html');

async function openPage(browser) {
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
  page.on('pageerror', e => console.error('PAGE ERROR:', e.message));
  await page.goto(url);
  await page.evaluate(() => fontsReady());
  return page;
}
const shot = (page, file, type = 'jpeg') =>
  page.locator('#c').screenshot({ path: file, type, ...(type === 'jpeg' ? { quality: 92 } : {}) });

(async () => {
  const browser = await chromium.launch();
  if (opt('--speech')) { // نص الحوار وأوقاته فقط (لتوليد الأصوات قبل التصيير)
    const page = await openPage(browser);
    fs.writeFileSync(path.join(out, 'speech.json'), JSON.stringify(await page.evaluate(() => getSpeech())));
    console.log('speech.json, DURATION', await page.evaluate(() => DURATION));
  } else if (opt('--frames')) {
    const page = await openPage(browser);
    for (const t of String(opt('--frames')).split(',').map(Number)) {
      await page.evaluate(t => renderAt(t), t);
      await shot(page, path.join(out, `preview_${t}.jpg`));
    }
  } else if (opt('--thumb')) {
    const page = await openPage(browser);
    await page.evaluate(() => renderThumb());
    await shot(page, path.join(out, 'thumb_full.png'), 'png');
    execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-i', path.join(out, 'thumb_full.png'), '-vf', 'scale=1280:720', path.join(dir, 'thumbnail.png')]);
  } else {
    const p0 = await openPage(browser);
    const DURATION = await p0.evaluate(() => DURATION);
    const sfx = await p0.evaluate(() => getSFX());
    const music = await p0.evaluate(() => getMusic());
    fs.writeFileSync(path.join(out, 'speech.json'), JSON.stringify(await p0.evaluate(() => getSpeech())));
    const video = path.join(out, 'video.mp4');
    if (!opt('--remux')) {
      const total = Math.round(DURATION * FPS);
      const frames = path.join(out, 'frames');
      fs.mkdirSync(frames, { recursive: true });
      const name = i => path.join(frames, String(i).padStart(6, '0') + '.jpg');
      // frames already rendered are kept (lets you re-run after an interruption)
      let done = 0;
      await Promise.all([...Array(WORKERS)].map(async (_, w) => {
        const page = await openPage(browser);
        for (let i = w; i < total; i += WORKERS) {
          if (!fs.existsSync(name(i))) {
            await page.evaluate(t => renderAt(t), i / FPS);
            await shot(page, name(i) + '.tmp.jpg');
            fs.renameSync(name(i) + '.tmp.jpg', name(i));
          }
          if (++done % 2400 === 0) console.log(`${done}/${total}`);
        }
      }));
      execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-framerate', String(FPS), '-i', path.join(frames, '%06d.jpg'),
        '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-t', String(DURATION), video]);
      if (!opt('--keep')) fs.rmSync(frames, { recursive: true });
    }
    // sound effects + music tracks
    fs.writeFileSync(path.join(out, 'sfx.json'), JSON.stringify(sfx));
    const sfxWav = path.join(out, 'sfx.wav'), musicWav = path.join(out, 'music.wav');
    execFileSync('python3', [path.join(__dirname, 'sfx.py'), path.join(out, 'sfx.json'), String(DURATION), sfxWav]);
    fs.writeFileSync(path.join(out, 'music.json'), JSON.stringify(music));
    execFileSync('python3', [path.join(__dirname, 'music.py'), path.join(out, 'music.json'), musicWav]);
    // voice: --audio file, else out/voice.wav if it exists
    const audio = opt('--audio') ? path.resolve(opt('--audio')) : (fs.existsSync(path.join(out, 'voice.wav')) ? path.join(out, 'voice.wav') : null);
    const ff = ['-y', '-loglevel', 'error', '-i', video, '-i', sfxWav, '-i', musicWav];
    let graph;
    if (audio) {
      ff.push('-i', audio);
      graph = '[3:a]aformat=channel_layouts=stereo,asplit=2[v1][v2];[2:a]volume=0.6[m0];[m0][v2]sidechaincompress=threshold=0.02:ratio=10:attack=15:release=400[m];[1:a]volume=0.45[s];[v1][s][m]amix=inputs=3:duration=first:normalize=0';
    } else {
      graph = '[2:a]volume=0.6[m];[1:a]volume=0.45[s];[s][m]amix=inputs=2:duration=first:normalize=0';
    }
    graph += ',loudnorm=I=-15:TP=-1.5:LRA=11,aresample=48000,aformat=channel_layouts=stereo[a]';
    ff.push('-filter_complex', graph, '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-t', String(DURATION), '-movflags', '+faststart', path.join(dir, `${ep}.mp4`));
    execFileSync('ffmpeg', ff);
    console.log('done →', path.join(dir, `${ep}.mp4`));
  }
  await browser.close();
})();
