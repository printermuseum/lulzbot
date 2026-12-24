#!/usr/bin/env python3
"""Builds one browsable git repo from the archive. Runs where the files are.
   build.py <archive dir> <plan.jsonl> <README.md> <new bare repo>
Every file is hashed while it is read and must match the manifest. One commit holds at most about 1.2 GB, so each
can be pushed on its own (GitHub takes 2 GB per push)."""
import hashlib, json, os, subprocess, sys, time
root, plan, readme, repo = sys.argv[1:5]
subprocess.run(['git', 'init', '-q', '--bare', '-b', 'main', repo], check=True)
fi = subprocess.Popen(['git', '-C', repo, 'fast-import', '--quiet', '--big-file-threshold=60m', '--depth=20'], stdin=subprocess.PIPE)
w = fi.stdin.write
who = f'raykholo <raykholo@users.noreply.github.com> {int(time.time())} -0500'
rows = [json.loads(l) for l in open(plan, encoding='utf8')]
def q(p): return ('"' + ''.join(c if c not in '"\\\n' else {'"': '\\"', '\\': '\\\\', '\n': '\\n'}[c] for c in p) + '"').encode('utf8')
marks, n = {}, 0
def blob(b):
    global n
    n += 1; w(b'blob\nmark :%d\ndata %d\n' % (n, len(b))); w(b); w(b'\n'); return n
batches, cur, size, known = [], [], 0, set()
for r in rows:
    s = 0 if r[3] in known else r[2]
    if cur and size + s > 1.2e9: batches.append(cur); cur, size = [], 0
    cur.append(r); size += s; known.add(r[3])
batches.append(cur); prev = None
for i, b in enumerate(batches, 1):
    out = []
    if i == 1: out.append((blob(open(readme, 'rb').read()), 'README.md'))
    for server, path, size, sha, name in sorted(b, key=lambda r: (os.path.splitext(r[4])[1].lower(), r[4].rsplit('/', 1)[-1])):
        if server == 'text': out.append((blob(path.encode()), name)); continue
        if sha not in marks:
            d = open(os.path.join(root, server, path), 'rb').read()
            if hashlib.sha256(d).hexdigest() != sha: sys.exit(f'sha256 differs: {path}')
            marks[sha] = blob(d)
        out.append((marks[sha], name))
    first, last = b[0][4].split('/'), b[-1][4].split('/')
    msg = (f'LulzBot files, part {i} of {len(batches)}: ' + '/'.join(first[:2]) + ' to ' + '/'.join(last[:2]) + '\n').encode()
    w(b'commit refs/heads/main\nmark :%d\n' % (10**9 + i) + f'author {who}\ncommitter {who}\n'.encode() + b'data %d\n' % len(msg) + msg)
    if prev: w(b'from :%d\n' % prev)
    for m, name in out: w(b'M 100644 :%d ' % m + q(name) + b'\n')
    w(b'\n'); prev = 10**9 + i
    print(f'{i}/{len(batches)}', flush=True)
fi.stdin.close()
if fi.wait(): sys.exit('fast-import failed')
got = subprocess.run(['git', '-C', repo, 'ls-tree', '-r', '-z', '--name-only', 'main'], capture_output=True, check=True).stdout.count(b'\0')
assert got == len(rows) + 1, (got, len(rows) + 1)
print('files', got); subprocess.run(['du', '-sm', repo])
