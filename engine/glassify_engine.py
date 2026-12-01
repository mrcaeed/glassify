"""Glassify engine CLI (bundled as glassify-engine.exe).

  gen <outdir> [theme] [--png]     folder / system / file-type icons of a theme
  app <src.png> <out.ico>          turn one app icon into glass
  apps <listfile>                  many at once (lines: src.png|out.ico), in parallel
  themes                           list themes as JSON
"""
import sys
from multiprocessing import freeze_support

if __name__ == "__main__":
    freeze_support()
    import glass_icons
    glass_icons.main(["glass_icons.py"] + sys.argv[1:])
