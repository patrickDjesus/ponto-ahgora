# Receita do PyInstaller: transforma o projeto em PontoAhgora.exe
from PyInstaller.utils.hooks import collect_submodules

ocultos = (collect_submodules("uvicorn") + collect_submodules("keyring.backends")
           + ["ahgora", "app", "entrar"])

a = Analysis(
    ["PontoAhgora.py"],
    pathex=["."],
    datas=[("static", "static"), ("config.toml", ".")],
    hiddenimports=ocultos,
    excludes=["tkinter"],
)
pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name="PontoAhgora",
          icon="icone.ico", console=False, upx=False)
coll = COLLECT(exe, a.binaries, a.datas, name="PontoAhgora", upx=False)
