#!/usr/bin/env python3
"""Splits a server's file list into packs of at most LIMIT unique bytes, along folder lines.
   plan.py <manifest.tsv[.xz]> <out.jsonl> [<paths to leave out.txt>]    one line per pack: name, folder, files [[path,size,sha256,mtime]...]"""
import collections, json, lzma, re, sys
LIMIT = 1.8e9
src, out = sys.argv[1:3]
held = set(open(sys.argv[3], encoding='utf8').read().split('\n')) if len(sys.argv) > 3 else set()
raw = (lzma.open if src.endswith('.xz') else open)(src, 'rb').read().decode('utf8')
rows = []
for l in raw.split('\n')[1:]:
    c = l.split('\t')
    if len(c) >= 6 and c[4] == 'ok' and c[0] not in held:
        rows.append([c[0], int(c[1]), c[2], int(c[5])])
packs = []
def unique(rs): return sum({r[2]: r[1] for r in rs}.values())
def add(folder, rs, label): packs.append({'folder': folder, 'label': label, 'files': rs})
def split(folder, rs):
    if unique(rs) <= LIMIT or len(rs) == 1:
        return add(folder, rs, folder)
    n = len(folder) + 1 if folder else 0
    subs, loose = collections.OrderedDict(), []
    for r in rs:
        rest = r[0][n:]
        if '/' in rest: subs.setdefault(rest.split('/')[0], []).append(r)
        else: loose.append(r)
    small = []
    for name, sr in subs.items():
        if unique(sr) >= 2e8: split(f'{folder}/{name}' if folder else name, sr)
        else: small += sr
    small += loose
    batch, k, chunks = [], 0, []
    for r in small:
        if batch and k + r[1] > LIMIT: chunks.append(batch); batch, k = [], 0
        batch.append(r); k += r[1]
    if batch: chunks.append(batch)
    for i, b in enumerate(chunks):
        add(folder, b, (folder + '/' if folder else '') + 'other-files' + (f'-{i+1}' if len(chunks) > 1 else ''))
split('', rows) if unique(rows) > LIMIT else add('', rows, 'all')
seen = collections.Counter()
with open(out, 'w', encoding='utf8') as f:
    for p in packs:
        name = re.sub(r'[^A-Za-z0-9._-]+', '_', p['label'].replace('/', '--')).strip('._-')[:180]
        seen[name.lower()] += 1
        if seen[name.lower()] > 1: name += f"_{seen[name.lower()]}"
        f.write(json.dumps({'name': name, 'folder': p['label'], 'files': p['files']}) + '\n')
assert sum(len(p['files']) for p in packs) == len(rows)
print(len(packs), 'packs,', len(rows), 'files,', round(sum(unique(p['files']) for p in packs) / 1e9, 1), 'GB before compression')
