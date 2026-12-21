# -*- mode: python ; coding: utf-8 -*-
"""
PyInstaller 打包配置
====================
把 web/ 界面和 scripts/ 诊断脚本一起打进单个 exe。
改了 Python 代码或脚本后，重新跑一次 build.bat 即可。
"""
from PyInstaller.utils.hooks import collect_data_files

datas = [
    ('web', 'web'),
    ('scripts', 'scripts'),
]
datas += collect_data_files('webview')

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=datas,
    hiddenimports=[
        'webview.platforms.win32',
        'paramiko',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=['tkinter', 'matplotlib', 'numpy', 'scipy', 'pandas'],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='UGREEN硬盘休眠排查工具',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,          # 无控制台窗口，纯桌面应用
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
