# build.spec
block_cipher = None

a = Analysis(['bilibili_downloader.py'],
             pathex=[],
             binaries=[],
             datas=[],
             hiddenimports=['PIL', 'requests', 'tkinter', 'urllib', 'io', 'os', 're', 'json', 'time', 'threading', 'platform', 'subprocess', 'webbrowser'],
             hookspath=[],
             runtime_hooks=[],
             excludes=[],
             win_no_prefer_redirects=False,
             win_private_assemblies=False,
             cipher=block_cipher,
             noarchive=False)
pyz = PYZ(a.pure, a.zipped_data,
             cipher=block_cipher)
exe = EXE(pyz,
          a.scripts,
          [],
          exclude_binaries=True,
          name='BilibiliDownloader',
          debug=False,
          bootloader_ignore_signals=False,
          strip=False,
          upx=True,
          console=False,
          icon='bilibili.ico')  # 你可以准备一个ICO图标文件
coll = COLLECT(exe,
               a.binaries,
               a.zipfiles,
               a.datas,
               strip=False,
               upx=True,
               upx_exclude=[],
               name='BilibiliDownloader')
