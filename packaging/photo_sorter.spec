# PyInstaller spec. Build from the repo root: pyinstaller packaging/photo_sorter.spec --noconfirm
# -*- mode: python ; coding: utf-8 -*-
import os
ROOT = os.path.abspath(os.path.join(SPECPATH, ".."))
block_cipher = None

a = Analysis(
    [os.path.join(SPECPATH, "entry.py")],
    pathex=[ROOT],
    datas=[],
    hiddenimports=["rawpy", "imagehash", "onnxruntime", "PySide6", "platformdirs"],
    excludes=["tkinter"],
)
pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)
exe = EXE(
    pyz, a.scripts, [],
    exclude_binaries=True,
    name="PhotoSorter",
    console=False,
)
coll = COLLECT(exe, a.binaries, a.zipfiles, a.datas, name="PhotoSorter")
