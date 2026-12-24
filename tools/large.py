#!/usr/bin/env python3
"""Uploads the files over GitHub's 100 MiB limit to the release "large-files". large.py <large.tsv> <host:archive dir> <temp dir> <index.tsv>
Files over 2 GB are packed with zstd and, if still too big, split. Resumable; each sha256 is checked on arrival here and on GitHub."""
import csv, glob, hashlib, json, os, subprocess, sys, time
tsv, src, tmp, index = sys.argv[1:5]; host, root = src.split(':'); REPO = 'printermuseum/lulzbot'; TAG = 'large-files'
os.makedirs(tmp, exist_ok=True)
if not os.path.exists(index): open(index, 'w').write('download\tbytes\tsha256\toriginal_sha256\toriginal_path\n')
done = {l.split('\t')[3] for l in open(index).read().split('\n')[1:] if l}
def sha(f):
    h = hashlib.sha256()
    with open(f, 'rb') as fh:
        while b := fh.read(1 << 20): h.update(b)
    return h.hexdigest()
def one(r):
    f = os.path.join(tmp, r['download']); q = "'" + f"{root}/{r['server']}/{r['path']}".replace("'", "'\\''") + "'"
    for x in glob.glob(glob.escape(f) + '*'): os.remove(x)
    with open(f, 'wb') as o: subprocess.run(['ssh', '-n', '-o', 'BatchMode=yes', '-o', 'ServerAliveInterval=30', '-o', 'ServerAliveCountMax=3', host, 'cat ' + q], stdout=o, check=True, timeout=3600)
    if sha(f) != r['sha256']: raise RuntimeError('arrived damaged')
    parts = [f]
    if int(r['size']) > 1.99e9:
        subprocess.run(['zstd', '-q', '-T2', '-10', '--long=27', '--rm', f], check=True); z = f + '.zst'
        if os.path.getsize(z) > 1.99e9:
            subprocess.run(['split', '-b', '1900000000', '-d', '-a', '2', z, z + '.part'], check=True); os.remove(z); parts = sorted(glob.glob(glob.escape(z) + '.part*'))
        else: parts = [z]
    for x in parts: subprocess.run(['gh', 'release', 'upload', TAG, x, '--clobber', '-R', REPO], check=True, timeout=7200, stdout=subprocess.DEVNULL)
    j = json.loads(subprocess.run(['gh', 'release', 'view', TAG, '-R', REPO, '--json', 'assets'], check=True, capture_output=True, text=True).stdout)
    have = {a['name']: a.get('digest') for a in j['assets']}; lines = ''
    for x in parts:
        h = sha(x); n = os.path.basename(x)
        if have.get(n) != 'sha256:' + h: raise RuntimeError(f'GitHub has a different {n}')
        lines += f"{n}\t{os.path.getsize(x)}\t{h}\t{r['sha256']}\t{r['server']}/{r['path']}\n"
    open(index, 'a').write(lines)
    for x in parts: os.remove(x)
rows = {}
for r in csv.DictReader(open(tsv, encoding='utf8'), delimiter='\t', quoting=csv.QUOTE_NONE): rows.setdefault(r['sha256'], r)
bad = 0
for i, r in enumerate(sorted(rows.values(), key=lambda r: int(r['size'])), 1):
    if r['sha256'] in done: continue
    for t in (1, 2, 3):
        try: one(r); print(f"{i}/{len(rows)} {r['download']} {int(r['size'])/1e6:.0f} MB", flush=True); break
        except Exception as e: print(f"{r['download']} attempt {t}: {e}", flush=True); time.sleep(60)
    else: bad += 1
print('finished,', bad, 'failed'); sys.exit(1 if bad else 0)
