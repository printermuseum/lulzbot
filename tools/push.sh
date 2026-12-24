#!/usr/bin/env bash
# Sends repos built by build.py to GitHub, one commit per push (2 GB limit per push). push.sh <build host:dir> <temp dir> <titles.tsv>
# New repos start private. Re-run to resume. A repo counts as done when GitHub's main is the commit we built.
set -uo pipefail
src=$1 tmp=$2 titles=$3 org=printermuseum; host=${src%%:*} dir=${src#*:}
export GIT_SSH_COMMAND='ssh -o BatchMode=yes -o ServerAliveInterval=30 -o ServerAliveCountMax=3'
mkdir -p "$tmp"; left=1
while [ $left -gt 0 ]; do
  left=0
  while IFS=$'\t' read -r -u 9 r title; do
    [ -e "$tmp/$r.done" ] && continue
    left=$((left+1))
    $GIT_SSH_COMMAND -n "$host" "test -e $dir/$r.ok" || continue
    mb=$($GIT_SSH_COMMAND -n "$host" "du -sm $dir/$r.git | cut -f1")
    if [ "$mb" -gt 9500 ]; then echo "$r is $mb MB: too large for one repo, skipped"; touch "$tmp/$r.done" "$tmp/$r.toolarge"; continue; fi
    while [ "$(df --output=avail -B1G "$tmp" | tail -1)" -lt 60 ]; do echo "waiting for disk space"; sleep 300; done
    echo "== $(date -Is) $r ($mb MB)"
    [ -d "$tmp/$r.git" ] || git clone -q --mirror "$src/$r.git" "$tmp/$r.git" || { rm -rf "$tmp/$r.git"; sleep 60; continue; }
    gh repo view "$org/$r" --json name >/dev/null 2>&1 || gh repo create "$org/$r" --private --description "LulzBot archive: $title" || continue
    url="https://github.com/$org/$r.git"; ok=1
    for c in $(git -C "$tmp/$r.git" rev-list --reverse main); do
      git -C "$tmp/$r.git" merge-base --is-ancestor "$c" "$(git ls-remote "$url" refs/heads/main | cut -f1)" 2>/dev/null && continue
      for try in 1 2 3; do timeout 7200 git -C "$tmp/$r.git" push -q "$url" "$c:refs/heads/main" 2>&1 | grep -vE 'larger than|recommended|Large File|^remote: *$' | tail -8
        [ "$(git ls-remote "$url" refs/heads/main | cut -f1)" = "$c" ] && break; sleep 60; [ $try = 3 ] && ok=0; done
      [ $ok = 1 ] || break; echo "  pushed $c"
    done
    if [ $ok = 1 ]; then gh repo edit "$org/$r" --default-branch main; touch "$tmp/$r.done"; rm -rf "${tmp:?}/$r.git"; echo "== $(date -Is) $r done"; else echo "$r FAILED"; fi
  done 9< "$titles"
  [ $left -gt 0 ] && sleep 60
done
echo "all repos sent"
