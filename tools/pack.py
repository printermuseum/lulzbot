#!/usr/bin/env python3
"""Writes one pack as a tar to stdout. Runs where the archive is: pack.py <server dir> < plan line (JSON).
Every file is hashed while it is read and must match the manifest, or the pack fails. Files with the same bytes are
stored once per pack (hard links); dates are the server's own, from the manifest."""
import hashlib, io, json, os, sys, tarfile
root = sys.argv[1]; p = json.loads(sys.stdin.readline())
out = tarfile.open(fileobj=sys.stdout.buffer, mode='w|', format=tarfile.PAX_FORMAT, bufsize=1 << 20)
class Hashing(io.RawIOBase):
    def __init__(s, f): s.f, s.h = f, hashlib.sha256()
    def read(s, n=-1):
        b = s.f.read(n); s.h.update(b); return b
first = {}
for path, size, sha, mtime in p['files']:
    t = tarfile.TarInfo(path); t.mtime = mtime; t.mode = 0o644
    if sha in first and size:
        t.type, t.linkname = tarfile.LNKTYPE, first[sha]; out.addfile(t); continue
    with open(os.path.join(root, path), 'rb') as f:
        if os.fstat(f.fileno()).st_size != size: sys.exit(f'size differs: {path}')
        t.size = size; h = Hashing(f); out.addfile(t, h)
        if h.h.hexdigest() != sha: sys.exit(f'sha256 differs: {path}')
    first[sha] = path
out.close()
