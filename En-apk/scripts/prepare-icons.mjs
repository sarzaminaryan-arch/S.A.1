import sharp from 'sharp';
import { access, mkdir, readFile } from 'node:fs/promises';
const icon = await readFile('public/icon.svg');
for (const size of [192, 512]) await sharp(icon).resize(size, size).png().toFile(`public/icon-${size}.png`);
try {
  await access('android/app/src/main/res');
  const densities = { mdpi: 48, hdpi: 72, xhdpi: 96, xxhdpi: 144, xxxhdpi: 192 };
  for (const [density, size] of Object.entries(densities)) {
    const directory = `android/app/src/main/res/mipmap-${density}`;
    await mkdir(directory, { recursive: true });
    await sharp(icon).resize(size, size).png().toFile(`${directory}/ic_launcher.png`);
    await sharp(icon).resize(size, size).png().toFile(`${directory}/ic_launcher_round.png`);
    await sharp(icon).resize(Math.round(size * 2.25), Math.round(size * 2.25)).png().toFile(`${directory}/ic_launcher_foreground.png`);
  }
} catch (error) { if (error.code !== 'ENOENT') throw error; }
console.log('EN-laxpartem app icons prepared.');
