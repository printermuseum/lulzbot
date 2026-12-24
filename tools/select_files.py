#!/usr/bin/env python3
"""Which files of the LulzBot servers belong here: the printers, their parts, electronics, manuals, firmware and software.
Left out: sample models, press and photo shoots, videos, filament tests, shipping labels, operating systems for boards
they tried, third-party toolkits, shop code, photos of test parts, and sliced G-code (it can be made again from the models)."""
import os, re
TOP = {'download': {'3D_Models', 'merchandise', 'filament'},
       'devel': {'3d_models', 'debian', 'video', 'photos', 'press', 'graphics', 'vr', 'tmp', 'case_studies', 'bq_ciclop', 'beaglebone', 'pcduino', 'test_documents', 'filament', 'Test-Files'}}
CODE = {'software', 'firmware'}
ANY = re.compile(r'(?i)^(olimex|linux-sunxi|u-boot-sunxi|sunxi.*|sdcard_images|samples?|novelt(y|ies)|test[_-]?prints?|merchandise|press(_kit)?|marketing|promo.*|events?|labels?|attic|video_and_photo|videos?|photos?|product_photos|audio|blender|animations?|packaging_art|store|build-resources|portablepython.*)$')
MEDIA = set('.mov .mp4 .avi .mkv .webm .ogv .mts .m4v .mpg .wav .au .ogg .mp3 .cr2 .nef .dng .xmp .psd .xcf .blend .blend1 .blend2 .gif .aup'.split())
def keep(server, path, size):
    p = path.split('/'); low = [x.lower() for x in p[:-1]]; ext = os.path.splitext(p[-1])[1].lower()
    if p[0] in TOP[server] or p[-1] == '.DS_Store': return False
    if any(ANY.match(x) for x in low): 
        i = next(i for i, x in enumerate(low) if ANY.match(x))
        if low[i] in ('olimex', 'linux-sunxi', 'u-boot-sunxi', 'sdcard_images', 'store', 'build-resources') or not CODE & set(low[:i]): return False
    if ext in ('.img', '.iso') or re.match(r'(?i)(qt-everywhere|portablepython|toolchain-|arduino-1\.)', p[-1]): return False
    if CODE & set(low): return True
    if ext in MEDIA: return False
    if ext in ('.gcode', '.gco'): return False
    if server == 'devel' and ext in ('.jpg', '.jpeg', '.png', '.tif', '.tiff', '.bmp'):
        return any(x.startswith(('documentation', 'production_docs', 'assembly')) for x in low)
    return not (ext in ('.jpg', '.jpeg', '.png') and any('original' in x for x in low))
