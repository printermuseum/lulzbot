#!/usr/bin/env python3
"""Plans which repo each file goes to. plan.py <download.tsv.xz> <devel.tsv.xz> <paths to leave out.txt> <out dir>
Writes <repo>.jsonl, one [server, path, size, sha256, name in repo] per file, and large.tsv: files over GitHub's
100 MiB limit, which go to a release (the repo gets a small text file with the link in their place)."""
import collections, json, lzma, re, sys
dl, dv, heldf, out = sys.argv[1:5]
held = set(open(heldf, encoding='utf8').read().split('\n'))
MAX = 99 * 2**20
TAZ_DEV_OLD = re.compile(r'^\d')
def repo(h, p):
    t, s = p[0], (p[1] if len(p) > 2 else '')
    if h == 'download':
        if t == 'TAZ': return 'lulzbot-taz' if re.match(r'^\d', s) else 'lulzbot-taz-pro-accessories'
        return 'lulzbot-mini' if t == 'Mini' else 'lulzbot-products'
    if t == 'TAZ':
        if s == 'accessories': return 'lulzbot-dev-taz-accessories'
        return 'lulzbot-dev-taz' if TAZ_DEV_OLD.match(s) else 'lulzbot-dev-taz-projects'
    if t == 'mini': return 'lulzbot-dev-mini-software' if 'software' in p[1:3] or s == 'accessories' else 'lulzbot-dev-mini'
    return 'lulzbot-dev'
files, uniq, large = collections.defaultdict(list), collections.defaultdict(dict), []
for h, f in (('download', dl), ('devel', dv)):
    for l in lzma.open(f, 'rb').read().decode('utf8').split('\n')[1:]:
        c = l.split('\t')
        if len(c) < 6 or c[0] in held: continue
        parts, size = c[0].split('/'), int(c[1]); r = repo(h, parts)
        name = '/'.join('dot-' + x[1:] if x.lower() in ('.git', '.gitmodules', '.gitattributes') else x for x in parts)
        if size > MAX: large.append((h, c[0], size, c[2], r, name))
        else: files[r].append([h + '.lulzbot.com', c[0], size, c[2], name]); uniq[r][c[2]] = size
seen, rows = {}, []
for h, p, s, sha, r, name in sorted(large):
    if sha not in seen:
        a = re.sub(r'[^A-Za-z0-9._-]+', '_', p.rsplit('/', 1)[-1]).strip('._-')
        if a.lower() in {x.lower() for x in seen.values()}: a = sha[:8] + '-' + a
        seen[sha] = a
    rows.append((h, p, s, sha, r, name, seen[sha]))
with open(out + '/large.tsv', 'w', encoding='utf8') as f:
    f.write('server\tpath\tsize\tsha256\trepo\tdownload\n')
    for h, p, s, sha, r, name, a in rows:
        f.write(f'{h}.lulzbot.com\t{p}\t{s}\t{sha}\t{r}\t{a}\n')
        parts = ' (in parts: join them, then unpack with zstd -d)' if s > 1.99e9 else ''
        files[r].append(['text', f'This file is too large for a GitHub repo ({s/1e6:.0f} MB).\nDownload: https://github.com/printermuseum/lulzbot/releases/tag/large-files\nFile name there: {a}{parts}\nsha256: {sha}\n', 0, '', name + '.LARGE-FILE.txt'])
for r, fs in sorted(files.items()):
    assert len({x[4] for x in fs}) == len(fs), r
    with open(f'{out}/{r}.jsonl', 'w', encoding='utf8') as f:
        for x in sorted(fs, key=lambda x: x[4]): f.write(json.dumps(x) + '\n')
    print(f'{r}\t{len(fs)} files\t{sum(uniq[r].values())/1e9:.1f} GB unique\tlongest path {max(len(x[4].encode()) for x in fs)}')
print(len(rows), 'large files,', len(seen), 'unique')
