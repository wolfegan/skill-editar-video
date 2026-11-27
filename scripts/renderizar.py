"""
Renderiza os projetos HyperFrames e exporta no formato escolhido para <projeto>/exportação/.

Uso:  python renderizar.py --projeto "F:/meu projeto" [--video ID ...] [--rascunho] [--workers 2]
  --rascunho   render rapido de previa (qualidade draft, vai para _trabalho/previas/)

Formato vem de projeto.json -> formato: {container: mp4|mov|webm, codec: h264|h265|prores|vp9, qualidade: rascunho|boa|alta|maxima}
So substitui o arquivo final quando o render termina sem erro.
"""
import argparse, os, shutil, subprocess, sys, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

sys.path.insert(0, os.path.dirname(__file__))
from comum import carregar, PASTAS   # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--projeto", default=".")
ap.add_argument("--video", action="append", default=[])
ap.add_argument("--rascunho", action="store_true")
ap.add_argument("--workers", default="2")
args = ap.parse_args()
PROJ, cfg, rot = carregar(args.projeto)
F = cfg["formato"]
W, H, FPS = F["largura"], F["altura"], F.get("fps", 30)
cont, codec = F.get("container", "mp4").lower(), F.get("codec", "h264").lower()
CRF = {"rascunho": 28, "boa": 20, "alta": 16, "maxima": 12}
qual = "rascunho" if args.rascunho else F.get("qualidade", "alta")
hf = shutil.which("hyperframes") or shutil.which("hyperframes.cmd")
if not hf:
    sys.exit("hyperframes nao encontrado (npm install -g hyperframes)")

sel = [v for v in rot["videos"] if not args.video or v["id"] in args.video]
dest_dir = os.path.join(PROJ, PASTAS["work"], "previas") if args.rascunho else os.path.join(PROJ, PASTAS["export"])
os.makedirs(dest_dir, exist_ok=True)

for v in sel:
    proj = os.path.join(PROJ, PASTAS["work"], "takes", v["id"], "proj")
    if not os.path.exists(os.path.join(proj, "index.html")):
        print(f"[{v['id']}] sem projeto de motion (rode gerar_motion.py)"); continue
    lint = subprocess.run([hf, "lint"], cwd=proj, capture_output=True, text=True, shell=os.name == "nt")
    if "0 errors" not in (lint.stdout + lint.stderr):
        print(f"[{v['id']}] LINT com erros:\n{lint.stdout[-1500:]}{lint.stderr[-800:]}"); continue
    ext = {"mp4": "mp4", "mov": "mov", "webm": "webm"}[cont]
    nome = f"{v['id']}_{W}x{H}_{FPS}fps" + ("_previa" if args.rascunho else "") + "." + ext
    final = os.path.join(dest_dir, nome)
    tmp = os.path.join(PROJ, PASTAS["work"], "takes", v["id"], "render_tmp." + ("mp4" if codec == "h265" else ext))
    cmd = [hf, "render", "--fps", str(FPS), "--workers", str(args.workers), "-o", tmp, "--quiet"]
    if cont == "mov":
        cmd += ["--format", "mov", "--prores-profile", "hq"]
    elif cont == "webm":
        cmd += ["--format", "webm", "--crf", str(CRF[qual] + 14)]
    else:
        cmd += ["--format", "mp4", "--crf", str(CRF[qual])] + (["--quality", "draft"] if args.rascunho else [])
    t0 = time.time()
    print(f"[{v['id']}] renderizando ({W}x{H} {FPS}fps, {cont}/{codec}, {qual})...", flush=True)
    r = subprocess.run(cmd, cwd=proj, capture_output=True, text=True, shell=os.name == "nt")
    if r.returncode != 0 or not os.path.exists(tmp):
        print(f"[{v['id']}] FALHOU\n{r.stdout[-2000:]}\n{r.stderr[-2000:]}"); continue
    if codec == "h265":   # HEVC: arquivo menor, mesma qualidade (tag hvc1 = toca no iPhone/Mac)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-c:v", "libx265", "-crf", str(CRF[qual] + 4), "-preset", "medium",
                        "-tag:v", "hvc1", "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", final], check=True)
        os.remove(tmp)
    elif cont == "mp4":   # faststart: comeca a tocar antes de baixar tudo (bom para redes/anuncios)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-c", "copy", "-movflags", "+faststart", final], check=True)
        os.remove(tmp)
    else:
        shutil.move(tmp, final)
    print(f"[{v['id']}] ok -> {final}  ({time.time() - t0:.0f}s)", flush=True)

# travas que o HyperFrames as vezes deixa para tras
for d in os.listdir(dest_dir):
    if d.startswith(".hf-transaction-"):
        shutil.rmtree(os.path.join(dest_dir, d), ignore_errors=True)
