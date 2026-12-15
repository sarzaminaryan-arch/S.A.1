"""Generate an authenticated-by-out-of-band-digest, content-addressed GP delta."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import zipfile

PREFIX = 'sa-gp-child/'
MIB = 1024 * 1024


def digest(data):
    return None if data is None else hashlib.sha256(data).hexdigest()


def read_release(path):
    files = {}
    with zipfile.ZipFile(path) as release:
        for item in release.infolist():
            if not item.filename.startswith(PREFIX) or item.is_dir():
                raise ValueError('Expected build.py release')
            name = item.filename[len(PREFIX):]
            if name in files:
                raise ValueError('Duplicate file')
            files[name] = release.read(item)
    style = files['style.css'].decode()
    version = re.search(r'^Version: (\d+\.\d+\.\d+)$', style, re.M)[1]
    if '\nTemplate: generatepress\n' not in style or f"define( 'SA_CHILD_VERSION', '{version}' );".encode() not in files['functions.php']:
        raise ValueError('Wrong theme or version')
    return version, files


def inventory(archive):
    version, files = read_release(archive)
    return {'version': version, 'theme': PREFIX, 'sha256': digest(archive.read_bytes()),
            'files': {k: [digest(v), len(v)] for k, v in files.items()}}


def build_delta(base, target, dest):
    info = json.loads(base.read_text()) if base.suffix == '.json' else inventory(base)
    if info['theme'] != PREFIX:
        raise ValueError('Base is not the GP child')
    old, before = info['version'], info['files']
    new, after = read_release(target)
    if tuple(map(int, old.split('.'))) >= tuple(map(int, new.split('.'))):
        raise ValueError('Expected version increase')
    rows, payload = [], {}
    for name in sorted(before.keys() | after.keys()):
        (old_hash, old_size), b = before.get(name, (None, 0)), after.get(name)
        if old_hash == digest(b):
            continue
        if not re.fullmatch(r'(?:[A-Za-z0-9_-]+/)*[A-Za-z0-9_-]+(?:\.[A-Za-z0-9_-]+)*\.(php|css|js|json|svg|png|jpg|jpeg|webp|woff2?|ttf|md|txt)', name):
            raise ValueError(name)
        if max(old_size, len(b or b'')) > 2*MIB:
            raise ValueError('Large file: use full release')
        if b is not None:
            payload[f'file-{len(rows)}'] = b
        rows.append(dict(path=name, old=old_hash, new=digest(b)))
    old_size = sum(before.get(row['path'], (None, 0))[1] for row in rows)
    if len(rows) > 64 or max(old_size, sum(map(len, payload.values()))) > 6*MIB:
        raise ValueError('Use full release')
    manifest = dict(format='sa-gp-delta/1', theme='sa-gp-child', base=old, target=new, files=rows)
    with zipfile.ZipFile(dest, 'x') as z:
        for name, data in {'manifest.json': json.dumps(manifest).encode(), **payload}.items():
            z.writestr(zipfile.ZipInfo(name), data, zipfile.ZIP_DEFLATED, compresslevel=9)
    if dest.stat().st_size > 4*MIB:
        dest.unlink()
        raise ValueError('Compressed delta too large')
    print(old, '->', new, len(rows), 'files, bytes:', dest.stat().st_size)
    print('SHA-256:', digest(dest.read_bytes()))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('base', 'target', 'dest'):
        parser.add_argument(key, type=Path)
    build_delta(**vars(parser.parse_args()))
