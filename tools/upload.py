#!/usr/bin/env python3
"""Packs and uploads every pack of a plan as release files, resumably.
   upload.py <plan.jsonl> <release tag> <server dir on NAS> <index.tsv> <temp dir>
Each file's sha256 is compared with the one GitHub reports before it goes into the index."""
import glob, hashlib, json, os, subprocess, sys, time
plan, tag, root, index, tmp = sys.argv[1:6]
REPO = 'printermuseum/lulzbot'
SSH = ['ssh', '-o', 'BatchMode=yes', '-o', 'ServerAliveInterval=30', '-o', 'ServerAliveCountMax=3', 'omv']
PACK = f"set -o pipefail; timeout 3600 nice python3 -I /root/printerdex-check/pack.py '{root}' | nice zstd -q -T2 -10 --long=27"
HEAD = 'file\tfolder\tfiles\tbytes_unpacked\tbytes\tsha256\n'
if not os.path.exists(index): open(index, 'w').write(HEAD)
done = {l.split('\t')[1] for l in open(index).read().split('\n')[1:] if l}
def sha(f):
    h = hashlib.sha256()
    with open(f, 'rb') as fh:
        while b := fh.read(1 << 20): h.update(b)
    return h.hexdigest()
def one(line):
    p = json.loads(line); base = os.path.join(tmp, p['name'] + '.tar.zst')
    for f in glob.glob(glob.escape(base) + '*'): os.remove(f)
    a = subprocess.Popen(SSH + [PACK], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    b = subprocess.Popen(['split', '-b', '1900000000', '-d', '-a', '2', '-', base + '.part'], stdin=a.stdout)
    a.stdout.close(); a.stdin.write(line.encode()); a.stdin.close()
    if a.wait() or b.wait(): raise RuntimeError(f'packing failed ({a.returncode})')
    parts = sorted(glob.glob(glob.escape(base) + '.part*'))
    if len(parts) == 1: os.rename(parts[0], base); parts = [base]
    rows = []
    for f in parts:
        n, h = os.path.basename(f), sha(f)
        subprocess.run(['gh', 'release', 'upload', tag, f, '--clobber', '-R', REPO], check=True, timeout=5400, stdout=subprocess.DEVNULL)
        rows.append((n, h, os.path.getsize(f)))
    out = subprocess.run(['gh', 'release', 'view', tag, '-R', REPO, '--json', 'assets'], check=True, capture_output=True, text=True).stdout
    remote = {x['name']: x for x in json.loads(out)['assets']}
    for n, h, s in rows:
        if n not in remote or remote[n].get('digest') != 'sha256:' + h or remote[n]['size'] != s: raise RuntimeError(f'GitHub has a different {n}')
    with open(index, 'a') as f:
        for i, (n, h, s) in enumerate(rows):
            f.write(f"{n}\t{p['folder']}\t{len(p['files']) if i == 0 else 0}\t{sum(x[1] for x in p['files']) if i == 0 else 0}\t{s}\t{h}\n")
    for f in parts: os.remove(f)
    return sum(r[2] for r in rows)
os.makedirs(tmp, exist_ok=True)
lines = [l for l in open(plan, encoding='utf8')]; bad = 0; total = 0; t0 = time.time()
for i, l in enumerate(lines, 1):
    name = json.loads(l)['folder']
    if name in done: continue
    for attempt in (1, 2, 3):
        try:
            total += one(l); print(f'{i}/{len(lines)} {name}  {total/1e9:.1f} GB sent, {total/1e6/(time.time()-t0):.1f} MB/s', flush=True); break
        except Exception as e:
            print(f'{name} attempt {attempt}: {e}', flush=True); time.sleep(60 * attempt)
    else: bad += 1
print(f'finished, {bad} packs failed'); sys.exit(1 if bad else 0)
