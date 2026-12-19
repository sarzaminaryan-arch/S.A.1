"""Build the independent GeneratePress child without repackaging the legacy updater."""
from pathlib import Path
import hashlib
import json

if __package__:
    from .delta import inventory
else:
    from delta import inventory
import shutil
import sys
import subprocess
import tempfile
import zipfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
THEMES = ROOT / 'wp-content/themes'
VERSION = '2.50.28'


def build(dest):
    with tempfile.TemporaryDirectory() as tmp:
        child = Path(tmp) / 'sa-gp-child'
        shutil.copytree(THEMES / 'sarzaminaryan-child', child, ignore=shutil.ignore_patterns('tests'))
        parent = THEMES / 'sarzaminaryan'
        for name in ('index.php', 'sidebar.php'):
            shutil.copyfile(parent / name, child / name)
        shutil.copytree(parent / 'assets', child / 'assets', dirs_exist_ok=True)
        # فاز ۴ (2.47.4): فایل‌های خودِ فرزند بر نسخهٔ والد مقدم‌اند (برگهٔ قلم متغیر).
        for own in ('assets/css/fonts.css',):
            shutil.copyfile(THEMES / 'sarzaminaryan-child' / own, child / own)
        subprocess.run(['git', 'apply', '--whitespace=nowarn', str(HERE / 'theme.patch')], cwd=child, check=True)
        shutil.copytree(HERE / 'files', child, dirs_exist_ok=True)
        css = child / 'assets/css/gp-access.css'
        with (child / 'assets/css/child.css').open('ab') as stream:
            stream.write(b'\n' + css.read_bytes())
        css.unlink()
        # فاز ۶: child.css بسته با gp-access تغییر کرده؛ نسخهٔ مینیفای هم‌گام دوباره ساخته می‌شود.
        sys.path.insert(0, str(HERE.parent / 'dev'))
        import importlib
        minify_css = importlib.import_module('minify-css')
        for name in ('child.css', 'm3.css'):
            src = child / 'assets/css' / name
            data = src.read_bytes()
            (child / 'assets/css' / name.replace('.css', '.min.css')).write_text(
                minify_css.header(data) + minify_css.minify(data.decode('utf-8')), 'utf-8', newline='\n')
        header = (child / 'style.css').read_text()
        assert 'Template: generatepress\n' in header and f'Version: {VERSION}\n' in header
        assert f"define( 'SA_CHILD_VERSION', '{VERSION}' );" in (child / 'functions.php').read_text()
        dest.parent.mkdir(exist_ok=True, parents=True)
        with zipfile.ZipFile(dest, 'w', compression=zipfile.ZIP_DEFLATED) as archive:
            for file in sorted(child.rglob('*')):
                if file.is_file():
                    info = zipfile.ZipInfo(file.relative_to(tmp).as_posix(), (2026, 12, 13, 0, 0, 0))
                    info.external_attr = 0o100644 << 16
                    archive.writestr(info, file.read_bytes(), zipfile.ZIP_DEFLATED, compresslevel=9)
        print(dest.name, hashlib.sha256(dest.read_bytes()).hexdigest())


if __name__ == '__main__':
    archive = ROOT / 'deliverables' / f'sa-gp-child-{VERSION}.zip'
    build(archive)
    baseline = HERE / 'baselines' / f'{VERSION}.json'
    baseline.parent.mkdir(exist_ok=True)
    result = inventory(archive)
    if baseline.exists() and json.loads(baseline.read_text()) != result:
        raise SystemExit('Existing release differs: bump the version instead of replacing the baseline.')
    baseline.write_text(json.dumps(result, indent=2, sort_keys=True) + '\n')
