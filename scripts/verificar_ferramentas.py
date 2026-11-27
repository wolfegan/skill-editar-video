"""
Confere (e opcionalmente instala) as ferramentas gratuitas usadas na edicao.

Uso:  python verificar_ferramentas.py            -> so mostra o que tem/falta
      python verificar_ferramentas.py --instalar -> instala o que faltar (pip/npm; FFmpeg/Node via winget/brew/apt)
"""
import importlib.util, platform, shutil, subprocess, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

SO = platform.system()   # Windows | Darwin | Linux
INST = "--instalar" in sys.argv


def ver(cmd):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=60, shell=(SO == "Windows"))
        return (r.stdout or r.stderr).strip().splitlines()[0] if r.returncode == 0 else None
    except Exception:
        return None


def pip(pkg):
    subprocess.run([sys.executable, "-m", "pip", "install", "-U", pkg], check=False)


SISTEMA = {
    "ffmpeg": {"Windows": "winget install --id Gyan.FFmpeg -e --accept-source-agreements --accept-package-agreements", "Darwin": "brew install ffmpeg", "Linux": "sudo apt install -y ffmpeg"},
    "node": {"Windows": "winget install --id OpenJS.NodeJS.LTS -e --accept-source-agreements --accept-package-agreements", "Darwin": "brew install node", "Linux": "sudo apt install -y nodejs npm"},
}

itens = [
    # nome, para que serve, como checar, como instalar
    ("Python 3.10+", "roda os scripts da skill", lambda: sys.version.split()[0] if sys.version_info >= (3, 10) else None, None),
    ("FFmpeg", "cortes, zoom, audio, conversao de formato, medicao de volume", lambda: ver(["ffmpeg", "-version"]), ("sys", "ffmpeg")),
    ("Node.js", "necessario para o HyperFrames", lambda: ver(["node", "--version"]), ("sys", "node")),
    ("HyperFrames", "motion graphics em HTML/GSAP renderizado em video", lambda: ver(["hyperframes", "--version"]), ("npm", "hyperframes")),
    ("Whisper (openai-whisper)", "transcricao com tempo de cada palavra -> legendas e animacoes no ritmo da fala",
     lambda: "ok" if importlib.util.find_spec("whisper") else None, ("pip", "openai-whisper")),
    ("yt-dlp", "baixar videos de referencia (YouTube, Instagram, TikTok...) para estudar",
     lambda: ver([sys.executable, "-m", "yt_dlp", "--version"]) or ver(["yt-dlp", "--version"]), ("pip", "yt-dlp")),
    ("OpenCV", "detecta o rosto para centralizar zoom e tela dividida", lambda: _cv(), ("pip", "opencv-python-headless<5")),
    ("NumPy", "medicoes de sincronia na verificacao", lambda: "ok" if importlib.util.find_spec("numpy") else None, ("pip", "numpy")),
]


def _cv():
    try:
        import cv2
        return cv2.__version__ if hasattr(cv2, "CascadeClassifier") else None   # OpenCV 5 removeu CascadeClassifier
    except Exception:
        return None


faltando = []
print(f"Sistema: {SO}\n")
for nome, uso, chk, how in itens:
    v = chk()
    print(f"  {'OK   ' if v else 'FALTA'} {nome:28s} {v or '':24s} -> {uso}")
    if not v: faltando.append((nome, how))

if not faltando:
    print("\nTudo pronto.")
    sys.exit(0)
if not INST:
    print("\nPara instalar o que falta:  python verificar_ferramentas.py --instalar")
    sys.exit(1)
for nome, how in faltando:
    if not how: print(f"  instale manualmente: {nome}"); continue
    kind, pkg = how
    print(f"\n>> instalando {nome}...")
    if kind == "pip": pip(pkg)
    elif kind == "npm":
        npm = shutil.which("npm") or shutil.which("npm.cmd")
        if not npm: print("  precisa do Node.js antes (instale e abra um terminal novo)"); continue
        subprocess.run([npm, "install", "-g", pkg], check=False, shell=(SO == "Windows"))
    elif kind == "sys":
        cmd = SISTEMA[pkg][SO]
        print("  ", cmd); subprocess.run(cmd, shell=True, check=False)
        print("  (feche e abra o terminal para o PATH atualizar)")
print("\nRode de novo sem --instalar para conferir.")
