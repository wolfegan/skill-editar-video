"""
Controle de qualidade ANTES de entregar. Roda em cada video exportado:
  1. arquivo: resolucao, fps, codec, duracao audio = video, loudness (LUFS) e pico
  2. sincronia: cada trecho cortado x bruto | plano aberto x plano fechado | audio final x A-roll | imagem final x A-roll/wide
  3. folhas de contato (PNG) para revisao visual em _trabalho/verificacao/

Uso:  python verificar.py --projeto "F:/meu projeto" [--video ID ...] [--rapido]
Sai com codigo 1 se algo reprovar. Tolerancia de sincronia: 2 quadros.
"""
import argparse, glob, json, os, re, subprocess, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from comum import carregar, achar_bruto, dims_exibidas, PASTAS   # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--projeto", default=".")
ap.add_argument("--video", action="append", default=[])
ap.add_argument("--rapido", action="store_true", help="pula a comparacao trecho x bruto (a mais lenta)")
args = ap.parse_args()
PROJ, cfg, rot = carregar(args.projeto)
F = cfg["formato"]; FPS = float(F.get("fps", 30)); LUFS = cfg.get("edicao", {}).get("loudness", -14)
WORK = os.path.join(PROJ, PASTAS["work"]); VER = os.path.join(WORK, "verificacao"); os.makedirs(VER, exist_ok=True)
TOL = 2.0 / FPS
falhas = []


_dims = {}


def frames(path, w=108, ss=None, n=None, pre=None):
    if path not in _dims: _dims[path] = dims_exibidas(path)
    W0, H0 = _dims[path]; h = int(round(w * H0 / W0 / 2) * 2)
    cmd = ["ffmpeg", "-v", "error"] + (["-ss", f"{ss:.4f}"] if ss is not None else []) + ["-i", path] +           (["-ss", f"{pre:.4f}"] if pre is not None else []) + (["-frames:v", str(n)] if n else []) +           ["-vf", f"scale={w}:{h},format=gray", "-f", "rawvideo", "-"]
    return np.frombuffer(subprocess.check_output(cmd), np.uint8).reshape(-1, h, w).astype(np.float32)


def pcm(path, sr=8000, ss=None, d=None):
    cmd = ["ffmpeg", "-v", "error", "-i", path] + (["-ss", f"{ss:.4f}"] if ss is not None else []) + (["-t", f"{d:.4f}"] if d else []) + \
          ["-vn", "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.check_output(cmd), np.float32)


def check(ok, msg):
    print(("   OK    " if ok else "   FALHA ") + msg)
    if not ok: falhas.append(msg)


def best_shift(a, b_seq, rng):
    errs = {k: np.mean(np.abs(a - b_seq[k])) for k in rng if 0 <= k < len(b_seq)}
    return min(errs, key=errs.get)


for v in [v for v in rot["videos"] if not args.video or v["id"] in args.video]:
    vid = v["id"]; tdir = os.path.join(WORK, "takes", vid)
    exp = sorted(glob.glob(os.path.join(PROJ, PASTAS["export"], vid + "_*")), key=os.path.getmtime)
    print(f"\n=== {vid}")
    if not exp: check(False, f"{vid}: nenhum arquivo exportado"); continue
    exp = exp[-1]; cuts = json.load(open(os.path.join(tdir, "cuts.json")))
    spd = cuts.get("velocidade", 1.0)

    # ---------- 1. arquivo
    st = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,codec_name,width,height,avg_frame_rate,duration", "-of", "json", exp]))["streams"]
    vs = next(s for s in st if s["codec_type"] == "video"); au = next((s for s in st if s["codec_type"] == "audio"), None)
    fr = eval(vs["avg_frame_rate"])
    check(vs["width"] == F["largura"] and vs["height"] == F["altura"], f"resolucao {vs['width']}x{vs['height']} (pedido {F['largura']}x{F['altura']})")
    check(abs(fr - FPS) < 0.05, f"fps {fr:.2f} (pedido {FPS:g}) codec {vs['codec_name']}")
    check(au is not None and abs(float(au["duration"]) - float(vs["duration"])) < 0.1, f"duracao video {float(vs['duration']):.2f}s / audio {float(au['duration']) if au else 0:.2f}s")
    log = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", exp, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    I = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", log)[-1]); pk = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", log)[-1])
    check(abs(I - LUFS) <= 1.5 and pk <= 0, f"loudness {I:.1f} LUFS (alvo {LUFS}), pico {pk:.1f} dBFS")

    # ---------- 2a. cada trecho (fechado e aberto) x bruto
    if not args.rapido:
        src = achar_bruto(PROJ, cuts["take"])
        for i, s in enumerate(cuts["segments"]):
            a, b = s["src"]
            if b - a < 1.4: continue
            off = 0.7
            R = frames(src, pre=a + off - 0.25, n=46)
            Ra = pcm(src, ss=a + off - 0.25, d=1.5)
            for kind in ("p", "w"):
                f = os.path.join(tdir, "seg", f"{kind}{i:02d}.mov")
                if not os.path.exists(f): continue
                S = frames(f, pre=off, n=16)
                if kind == "w":
                    errs = [np.mean(np.abs(S - R[k:k + 16][:, :S.shape[1], :S.shape[2]])) if R.shape[1:] == S.shape[1:] else 1e9 for k in range(0, 30)]
                    vk = (int(np.argmin(errs)) - 15) / FPS if min(errs) < 1e8 else 0.0
                    sa = pcm(os.path.join(tdir, "seg", f"p{i:02d}.mov"), ss=off, d=1.0)
                    c = np.correlate(Ra, sa, "valid"); ak = (np.argmax(c) - 2000) / 8000
                    check(abs(vk - ak) <= TOL, f"trecho {i} (bruto {a:.1f}s): imagem x voz {1000 * (vk - ak):+.0f}ms")
                    dp = float(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=duration", "-of", "csv=p=0", os.path.join(tdir, "seg", f"p{i:02d}.mov")]))
                    dw = float(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=duration", "-of", "csv=p=0", f]))
                    check(abs(dp - dw) <= TOL, f"trecho {i}: plano aberto {dw:.2f}s = plano fechado {dp:.2f}s")

    # ---------- 2b. audio final x A-roll (desvio ao longo do tempo)
    A = pcm(os.path.join(tdir, "punch.mp4"), 16000); E = pcm(exp, 16000); worst = 0
    for t in np.arange(0.5, len(A) / 16000 - 2.5, 1.5):
        s0 = int(t * 16000); a = A[s0:s0 + 16000]
        if np.std(a) < 1e-3: continue
        best = max(((np.dot(a, E[s0 + l:s0 + l + 16000]) / (np.linalg.norm(a) * np.linalg.norm(E[s0 + l:s0 + l + 16000]) + 1e-9), l)
                    for l in range(-3200, 3201, 16) if s0 + l >= 0 and s0 + l + 16000 <= len(E)), default=(0, 0))
        worst = max(worst, abs(best[1]) / 16000)
    check(worst <= TOL, f"audio do video final x A-roll: desvio maximo {worst * 1000:.0f}ms")

    # ---------- 2c. imagem final x A-roll (tela cheia) e x wide (tela dividida), quadro a quadro
    # compara cada quadro com os vizinhos (+-12) da fonte; usa mediana de ~0,5 s para nao confundir quadros parados
    Ex = frames(exp, 216); Pu = frames(os.path.join(tdir, "punch.mp4"), 216); Wd = frames(os.path.join(tdir, "wide.mp4"), 216)
    html = open(os.path.join(tdir, "proj", "index.html"), encoding="utf-8").read()
    spec = json.loads(re.search(r"const SPEC = (\{.*?\});\n", html, re.S).group(1))
    hh, ww = Ex.shape[1], Ex.shape[2]; vert = spec["layout"]["split"] == "vertical"
    sc = ww / 1080; seam = int(spec["layout"]["seam"] * sc); dD = int(round(spec["wideD"] * sc))
    amostras = []   # (t, k)
    for f in range(int(FPS * 1.8), min(len(Ex), len(Pu)) - 13, 3):
        t = f / FPS
        if t > cuts["speechEnd"] - 0.3: break
        dentro = any(a + 0.65 <= t <= b - 0.05 for a, b in spec["splits"])
        perto = any(a - 0.3 <= t < a + 0.65 or b - 0.05 < t <= b + 0.6 for a, b in spec["splits"]) or any(-0.05 < t - c < 0.45 for c in spec["cuts"])
        # o empurrao de zoom do gancho (1.0 -> 1.05) fica ate o 1o corte/volta de tela dividida: imagem nao e comparavel 1:1
        reset = min([c + 0.4 for c in spec["cuts"]] + [b + 0.9 for a, b in spec["splits"]] + [1e9])
        if perto or (not dentro and t < reset): continue
        if dentro:   # parte de baixo do plano aberto (abaixo da legenda)
            if vert: y0, y1, x0, x1, sy, sx = max(seam + 8, int(hh * 0.66)), hh - 6, 10, ww - 10, dD, 0
            else: y0, y1, x0, x1, sy, sx = 10, int(hh * 0.70), seam + 8, ww - 8, 0, dD
            src = Wd
        else:        # parte de cima da tela cheia (acima da legenda)
            y0, y1, x0, x1, sy, sx, src = int(hh * 0.12), int(hh * 0.5), 10, ww - 10, 0, 0, Pu
        a_ = Ex[f, y0:y1, x0:x1]
        errs = [np.mean(np.abs(a_ - src[f + k, y0 - sy:y1 - sy, x0 - sx:x1 - sx])) if 0 <= f + k < len(src) else 1e9 for k in range(-12, 13)]
        if min(errs) < 0.97 * np.median(errs):   # so conta quadros com movimento suficiente para decidir
            amostras.append((t, int(np.argmin(errs)) - 12))
    ruins = []
    for j in range(len(amostras)):
        janela = [k for t, k in amostras if abs(t - amostras[j][0]) <= 0.25]
        if len(janela) >= 4 and abs(np.median(janela)) > 2: ruins.append((round(amostras[j][0], 1), float(np.median(janela))))
    check(not ruins, f"imagem final acompanha o A-roll/plano aberto ({len(amostras)} amostras)" + (f" -> fora em {ruins[:8]} quadros" if ruins else ""))

    # ---------- 3. folha de contato (2 quadros/s) para revisao visual
    folha = os.path.join(VER, f"{vid}_folha.png")
    cols = 8 if vert else 5
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", exp, "-vf", f"fps=2,scale={'180:-2' if vert else '320:-2'},tile={cols}x{int(np.ceil(float(vs['duration']) * 2 / cols))}", "-frames:v", "1", folha])
    print(f"   folha de contato: {folha}")

print("\nRESULTADO:", "APROVADO" if not falhas else f"{len(falhas)} FALHA(S)")
sys.exit(1 if falhas else 0)
