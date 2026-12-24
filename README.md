# LulzBot archive

LulzBot (Aleph Objects, later FAME 3D) put its design files, manuals, firmware and software on two public servers. This
is what matters for the printers from them, saved in December 2026: 283,781 files, 72 GB. Browse them as folders:

| Repo | What is in it |
|---|---|
| [lulzbot-taz](https://github.com/printermuseum/lulzbot-taz) | Every TAZ, tool heads and accessories: released files |
| [lulzbot-mini-and-early](https://github.com/printermuseum/lulzbot-mini-and-early) | Mini, AO-100, AO-101, KITTAZ, Prusa Mendel, Cura and Marlin: released files |
| [lulzbot-taz-development](https://github.com/printermuseum/lulzbot-taz-development) | TAZ prototypes and research projects |
| [lulzbot-mini-and-early-development](https://github.com/printermuseum/lulzbot-mini-and-early-development) | Mini prototypes, electronics, extruders and hot ends |

- **Files over 100 MB** are in the [large files release](https://github.com/printermuseum/lulzbot/releases/tag/large-files).
  A small `NAME.LARGE-FILE.txt` in the folder links there.
- **Left out:** sample models, press photos, videos, filament tests, shipping labels, operating systems for boards they
  tried, third-party toolkits, web-shop code and sliced G-code. The Printer Museum keeps those offline. [`manifests/`](manifests)
  lists everything that was on both servers, 366,991 files, with size, sha256 and date (`xz -dk` unpacks a list).
- Folders called `.git` on the server are `dot-git` here.

**Licence:** the development server says "Unless otherwise noted, all files in this archive are licensed under the GPLv3
and/or CC BY SA 4.0." A file with its own licence keeps it. This is Aleph Objects' and FAME 3D's work, not ours, and the
archive isn't affiliated with LulzBot. Something here that shouldn't be? Open an issue and it will be taken down.
