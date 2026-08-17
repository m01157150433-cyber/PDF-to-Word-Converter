# -*- mode: python ; coding: utf-8 -*-
# 先打包 converter_app.exe，再打包本文件，会把转换器与默认用户库打进 main.exe

import os

block_cipher = None
base_dir = os.path.abspath('.')
dist_dir = os.path.join(base_dir, 'dist')

datas = []
converter_exe = os.path.join(dist_dir, 'converter_app.exe')
users_json = os.path.join(dist_dir, 'users.json')

if os.path.exists(converter_exe):
    datas.append((converter_exe, '.'))
if os.path.exists(users_json):
    datas.append((users_json, '.'))

a = Analysis(
    ['main.py'],
    pathex=[base_dir],
    binaries=[],
    datas=datas,
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='ConverterApp',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
