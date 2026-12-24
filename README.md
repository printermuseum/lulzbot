# LulzBot archive

Every file LulzBot (Aleph Objects, later FAME 3D) published on its two file servers, saved from 2026-12-21 to
2026-12-23: CAD, drawings, firmware, electronics, manuals, test files and photos for the AO-100 to the TAZ and Mini.

| Server | What it holds | Files | Size | Downloads |
|---|---|---|---|---|
| download.lulzbot.com | Released products | 200,804 | 85 GB | [release `download`](../../releases/tag/download) |
| devel.lulzbot.com | Development files | 166,187 | 137 GB | [release `devel`](../../releases/tag/devel) |

## Find and download

1. Look up the folder in [`index/download.tsv`](index/download.tsv) or [`index/devel.tsv`](index/devel.tsv): each line
   is one download, its folder on the server, its size and its sha256.
2. To find a single file, unpack a list from [`manifests/`](manifests) (`xz -dk`) and search it: every path, size,
   sha256 and server date.
3. Download from the release and unpack: `tar -I zstd -xf NAME.tar.zst` on Linux, `tar -xf NAME.tar.zst` on macOS and
   Windows 11. Paths inside are the server's own.
4. A download in parts (`.part00`, `.part01` …): join first, `cat NAME.tar.zst.part* > NAME.tar.zst`.

Two files are listed but not included here, because they hold business details or a password-like key.

## Licence

The development server's own notice reads: "Unless otherwise noted, all files in this archive are licensed under the
GPLv3 and/or CC BY SA 4.0." Some files carry their own licence, such as the 3D models and third-party software; that
one applies. The designs are Aleph Objects' and FAME 3D's work, not ours. This archive isn't run by or affiliated with
LulzBot. The scripts in `tools/` are MIT.

Something here that shouldn't be? Open an issue and it will be taken down.
