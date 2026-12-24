#!/usr/bin/env python3
"""Streams the built repos and the large files from the storage host to GitHub. Nothing is written to a local disk.
   send.py <ssh host> <archive dir> <repos dir> <titles.tsv> <large.tsv> <large index.tsv>
Repos: speaks Git's push protocol itself, one commit per push, with the pack made on the storage host. Large files go
to the release "large-files"; those over 2 GB are packed with zstd (and split) on the storage host first.
Resumable: GitHub's own state (branch tip, file sha256) decides what is still to do. New repos start private."""
import base64, csv, hashlib, http.client, json, os, shlex, subprocess, sys, time
host, archive, repos, titles, large, index = sys.argv[1:7]
ORG, FRONT, TAG = 'printermuseum', 'printermuseum/lulzbot', 'large-files'
SSH = ['ssh', '-o', 'BatchMode=yes', '-o', 'ServerAliveInterval=30', '-o', 'ServerAliveCountMax=3', host]
def token(): return subprocess.run(['gh', 'auth', 'token'], capture_output=True, text=True, check=True).stdout.strip()
def remote(cmd, **k): return subprocess.run(SSH[:1] + ['-n'] + SSH[1:] + [cmd], capture_output=True, text=True, check=True, **k).stdout.strip()
def gh(*a): return subprocess.run(['gh', *a], capture_output=True, text=True, check=True).stdout
def log(*a): print(time.strftime('%H:%M'), *a, flush=True)
def tip(r):
    a = 'AUTHORIZATION: basic ' + base64.b64encode(f'x-access-token:{token()}'.encode()).decode()
    env = dict(os.environ, GIT_CONFIG_COUNT='1', GIT_CONFIG_KEY_0='http.extraHeader', GIT_CONFIG_VALUE_0=a, GIT_TERMINAL_PROMPT='0')
    return subprocess.run(['git', 'ls-remote', f'https://github.com/{ORG}/{r}.git', 'refs/heads/main'], capture_output=True, text=True, check=True, env=env).stdout[:40]
def push(r, old, new):
    revs = new + ('' if old == '0' * 40 else f'\\n^{old}') + '\\n'
    p = subprocess.Popen(SSH[:1] + ['-n'] + SSH[1:] + [f"printf '{revs}' | nice git -C {repos}/{r}.git pack-objects -q --revs --stdout --threads=2"], stdout=subprocess.PIPE)
    first = p.stdout.read(1 << 20)  # wait for the pack before opening the connection, or GitHub gives up
    line = f'{old} {new} refs/heads/main\0 report-status agent=git/2.39'.encode(); sent = [0]
    def body():
        yield b'%04x' % (len(line) + 4) + line + b'0000'
        b = first
        while b: sent[0] += len(b); yield b; b = p.stdout.read(1 << 20)
        if p.wait(): raise RuntimeError('making the pack failed')
    c = http.client.HTTPSConnection('github.com', timeout=1800)
    c.request('POST', f'/{ORG}/{r}.git/git-receive-pack', body=body(), encode_chunked=True, headers={'Transfer-Encoding': 'chunked', 'User-Agent': 'git/2.39',
        'Content-Type': 'application/x-git-receive-pack-request', 'Accept': 'application/x-git-receive-pack-result',
        'Authorization': 'Basic ' + base64.b64encode(f'x-access-token:{token()}'.encode()).decode()})
    a = c.getresponse(); t = a.read(); c.close()
    if a.status != 200 or b'unpack ok' not in t or b'ng refs' in t: raise RuntimeError(f'{a.status} {t[:600]!r}')
    return sent[0]
def send_repo(r, title):
    mb = int(remote(f'du -sm {repos}/{r}.git | cut -f1'))
    if mb > 9500: log(r, f'is {mb} MB: over the limit for one repo, not sent'); return False
    if subprocess.run(['gh', 'repo', 'view', f'{ORG}/{r}'], capture_output=True).returncode:
        gh('repo', 'create', f'{ORG}/{r}', '--private', '--description', f'LulzBot archive: {title}'); time.sleep(3)
    commits = remote(f'git -C {repos}/{r}.git rev-list --reverse main').split(); have = tip(r)
    if have and have not in commits: raise RuntimeError(f'{r} on GitHub has other commits')
    for i, c in enumerate(commits):
        if have in commits[i:]: continue
        n = push(r, commits[i - 1] if i else '0' * 40, c)
        if tip(r) != c: raise RuntimeError('GitHub did not take the commit')
        log(f'{r} {i+1}/{len(commits)}, {n/1e6:.0f} MB')
    log(r, 'done', f'{mb} MB'); return True
def upload(rid, name, path, size):
    p = subprocess.Popen(SSH[:1] + ['-n'] + SSH[1:] + ['cat ' + shlex.quote(path)], stdout=subprocess.PIPE); h = hashlib.sha256()
    class Body:
        def read(s, n=-1): b = p.stdout.read(1 << 20); h.update(b); return b
    c = http.client.HTTPSConnection('uploads.github.com', timeout=1800)
    c.request('POST', f'/repos/{FRONT}/releases/{rid}/assets?name={name}', body=Body(), headers={'Content-Length': str(size), 'Content-Type': 'application/octet-stream', 'User-Agent': 'printermuseum-archive', 'Authorization': 'Bearer ' + token()})
    a = c.getresponse(); t = a.read(); c.close(); p.kill()
    if a.status != 201: raise RuntimeError(f'{a.status} {t[:300]!r}')
    j = json.loads(t)
    if j.get('digest') not in (None, 'sha256:' + h.hexdigest()) or j['size'] != size: raise RuntimeError('GitHub received something else')
    return h.hexdigest()
def send_large(r, rid):
    p = f"{archive}/{r['server']}/{r['path']}"; size = int(r['size']); tmp = f"{repos}/large"; z = f"{tmp}/{r['download']}.zst"
    if size > 1.99e9:
        remote(f"mkdir -p {tmp}; rm -f {shlex.quote(z)}*; nice zstd -q -T2 -10 --long=27 {shlex.quote(p)} -o {shlex.quote(z)} && if [ $(stat -c %s {shlex.quote(z)}) -gt 1990000000 ]; then split -b 1900000000 -d -a 2 {shlex.quote(z)} {shlex.quote(z)}.part && rm {shlex.quote(z)}; fi", timeout=7200)
        parts = [x.split(' ', 1) for x in remote(f"stat -c '%s %n' {shlex.quote(z)}*").split('\n')]
    else: parts = [[size, p]]
    out = ''
    for s, f in parts:
        name = r['download'] if size <= 1.99e9 else os.path.basename(f); s = int(s)
        for a in json.loads(gh('api', f'repos/{FRONT}/releases/{rid}/assets?per_page=100', '--paginate', '--slurp')):
            for x in a:
                if x['name'] == name: gh('api', '-X', 'DELETE', f"repos/{FRONT}/releases/assets/{x['id']}")
        d = upload(rid, name, f, s)
        if size <= 1.99e9 and d != r['sha256']: raise RuntimeError('sha256 differs from the manifest')
        out += f"{name}\t{s}\t{d}\t{r['sha256']}\t{r['server']}/{r['path']}\n"
    open(index, 'a').write(out)
    if size > 1.99e9: remote(f'rm -f {shlex.quote(z)}*')
def tries(what, f, *a):
    for t in (1, 2, 3):
        try: return f(*a)
        except Exception as e: log(what, f'attempt {t}:', str(e)[:700]); time.sleep(60 * t)
    return False
todo = [l.rstrip('\n').split('\t') for l in open(titles)]; bad = []
if not os.path.exists(index): open(index, 'w').write('download\tbytes\tsha256\toriginal_sha256\toriginal_path\n')
rid = json.loads(gh('api', f'repos/{FRONT}/releases/tags/{TAG}'))['id']; done = {l.split('\t')[3] for l in open(index).read().split('\n')[1:] if l}
rows = {}
for r in csv.DictReader(open(large, encoding='utf8'), delimiter='\t', quoting=csv.QUOTE_NONE): rows.setdefault(r['sha256'], r)
big = sorted((r for r in rows.values() if r['sha256'] not in done), key=lambda r: int(r['size']))
while todo or big:
    ready = tries('list', remote, f'ls {repos}') or ''; ready = {x[:-3] for x in ready.split() if x.endswith('.ok')}
    now = [t for t in todo if t[0] in ready]
    if now:
        t = now[0]; todo.remove(t)
        if not tries(t[0], send_repo, *t): bad.append(t[0])
    elif big:
        r = big.pop(0)
        if tries(r['download'], send_large, r, rid) is False: bad.append(r['download'])
        else: log(f"large file {r['download']}, {int(r['size'])/1e6:.0f} MB, {len(big)} left")
    else: time.sleep(60)
log('finished, failed:', bad or 'none'); sys.exit(1 if bad else 0)
