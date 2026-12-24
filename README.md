# LulzBot archive

Every file LulzBot (Aleph Objects, later FAME 3D) published on its two file servers, saved in December 2026: CAD,
drawings, firmware, electronics, manuals, test files and photos, from the AO-100 to the TAZ and Mini. 366,991 files,
222 GB. You can browse them here as normal folders. GitHub limits a repo to 10 GB, so they are spread over several.

## Released products (download.lulzbot.com)

| Repo | What is in it |
|---|---|
| [lulzbot-mini](https://github.com/printermuseum/lulzbot-mini) | LulzBot Mini 1 and 2 |
| [lulzbot-products](https://github.com/printermuseum/lulzbot-products) | AO-100, AO-101, KITTAZ, SideKick, software and 3D models |
| [lulzbot-taz-pro-accessories](https://github.com/printermuseum/lulzbot-taz-pro-accessories) | TAZ Pro, Workhorse, tool heads and accessories |
| [lulzbot-taz](https://github.com/printermuseum/lulzbot-taz) | TAZ 1.0 to 6.x |

## Development files (devel.lulzbot.com)

| Repo | What is in it |
|---|---|
| [lulzbot-dev](https://github.com/printermuseum/lulzbot-dev) | Electronics, filament tests, extruders, documents and early machines |
| [lulzbot-dev-mini](https://github.com/printermuseum/lulzbot-dev-mini) | Mini prototypes by code name |
| [lulzbot-dev-mini-software](https://github.com/printermuseum/lulzbot-dev-mini-software) | Mini software and accessories |
| [lulzbot-dev-taz-accessories](https://github.com/printermuseum/lulzbot-dev-taz-accessories) | TAZ tool heads and accessories |
| [lulzbot-dev-taz-projects](https://github.com/printermuseum/lulzbot-dev-taz-projects) | TAZ prototypes and research projects by code name |
| [lulzbot-dev-taz](https://github.com/printermuseum/lulzbot-dev-taz) | TAZ 2.0 to 6.x |

## Find a file

- Know the machine? Open its repo above. The folders are the server's own.
- Know the name? Download a list from [`manifests/`](manifests), unpack it (`xz -dk FILE`) and search it. It has every
  path with its size, sha256 and server date. Git doesn't keep file dates, so the lists are where those are.
- Files over 100 MB are in the [large files release](https://github.com/printermuseum/lulzbot/releases/tag/large-files).
  Where one belongs, the folder has a small `NAME.LARGE-FILE.txt` with the link.
  [`index/large-files.tsv`](index/large-files.tsv) lists them all. Names ending in `.zst` unpack with `zstd -d`; join
  `.part00`, `.part01` … first (`cat NAME.part* > NAME`).

Two differences from the servers: folders and files named `.git`, `.gitmodules` or `.gitattributes` are called `dot-git`
and so on, because Git doesn't store them as they are. And two files are listed but left out, because they hold business
details or a password-like key.

## Licence

The development server's own notice reads: "Unless otherwise noted, all files in this archive are licensed under the
GPLv3 and/or CC BY SA 4.0." Some files carry their own licence, such as the 3D models and third-party software; that
one applies. The designs are Aleph Objects' and FAME 3D's work, not ours. This archive isn't run by or affiliated with
LulzBot. The scripts in `tools/` are MIT.

Something here that shouldn't be? Open an issue and it will be taken down.
