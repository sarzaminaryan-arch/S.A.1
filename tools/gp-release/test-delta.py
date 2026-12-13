"""Offline round-trip test against the actual recorded release inventory."""
import hashlib
import json
import tempfile
import zipfile
from pathlib import Path
from delta import PREFIX, build_delta, read_release

here = Path(__file__).resolve().parent
baseline = here / 'baselines/2.46.8.json'
archive = here.parents[1] / 'deliverables/sa-gp-child-2.46.8.zip'
with tempfile.TemporaryDirectory() as tmp:
    target = Path(tmp) / 'target.zip'
    patch = Path(tmp) / 'patch.zip'
    original = read_release(archive)[1]
    new = original.copy()
    for name in ['style.css', 'functions.php']:
        new[name] = new[name].replace(b'2.46.8', b'2.46.9')
    new['assets/css/trip.css'] += b'\n/* test */\n'
    del new['readme.txt']
    new['inc/delta-test.php'] = b'<?php // test\n'
    with zipfile.ZipFile(target, 'w') as f:
        for key in sorted(new):
            f.writestr(PREFIX + key, new[key])
    build_delta(baseline, target, patch)
    with zipfile.ZipFile(patch) as z:
        rows = json.loads(z.read('manifest.json'))['files']
        assert len(rows) == 5 and len(z.namelist()) == 5
        for i, row in enumerate(rows):
            path = row['path']
            if path in original:
                assert hashlib.sha256(original[path]).hexdigest() == row['old']
            else:
                assert row['old'] is None
            if row['new'] is None:
                del original[path]
            else:
                original[path] = z.read(f'file-{i}')
                assert hashlib.sha256(original[path]).hexdigest() == row['new']
    assert original == new
    print('PASS: exact reconstruction of all files, including additions and removals')
