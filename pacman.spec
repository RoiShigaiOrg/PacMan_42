from PyInstaller.utils.hooks import collect_all
mlx_datas, mlx_binaries, mlx_hidden = collect_all("mlx")
a = Analysis(
    ["pac-man.py"],
    binaries=mlx_binaries,
    datas=[
        ("assets", "assets"),
        ("config.json", "."),
    ] + mlx_datas,
    hiddenimports=mlx_hidden,
    excludes=["pytest", 
        "mypy", 
        "flake8", 
        "mlx.test",
        "tkinter"
    ],
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="pacman",
    console=True,
    contents_directory="release",
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    name="PacMan_42",
)
