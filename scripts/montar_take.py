"""
Monta o A-roll de UM video (um take bruto) no tamanho/FPS escolhidos no projeto.

Saidas em <projeto>/_trabalho/takes/<video_id>/:
  punch.mp4   video com punch-ins (zoom alternado a cada corte) + audio tratado  -> tela cheia
  wide.mp4    MESMOS tempos, enquadramento aberto, sem audio                     -> metade da tela dividida
  cuts.json   segmentos (tempo no bruto -> tempo no video), enquadramento, rosto
  punch.json  transcricao Whisper (palavra a palavra) do punch.mp4 -> ancora legendas e animacoes

Uso:
  python montar_take.py --projeto "F:/meu projeto" --video 01_Gancho
  python montar_take.py --projeto "F:/meu projeto" --todos
O video (take, trechos extras a remover) vem de _trabalho/roteiro.json; tamanho/fps/edicao de _trabalho/projeto.json.
"""
import argparse, json, os, re, subprocess, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import cv2

sys.path.insert(0, os.path.dirname(__file__))
from comum import carregar, achar_bruto, transcrever, dims_exibidas, run   # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--projeto", default=".")
ap.add_argument("--video", action="append", default=[])
ap.add_argument("--todos", action="store_true")
args = ap.parse_args()
PROJ, cfg, rot = carregar(args.projeto)
FMT, ED, LEG = cfg["formato"], cfg.get("edicao", {}), cfg.get("legendas", {})
W, H, FPS = int(FMT["largura"]), int(FMT["altura"]), FMT.get("fps", 30)
SPEED = float(ED.get("velocidade", 1.0))
END_HOLD = float(ED.get("segura_final", 2.0))
PAD = float(ED.get("respiro", 0.07))
MIN_GAP = float(ED.get("pausa_min", 0.28))
SIL_DB = ED.get("silencio_db", -35)
ZOOMS = ED.get("punch_in", [1.44, 1.71])
FACE_Y = float(ED.get("rosto_altura", 0.37))
LUFS = ED.get("loudness", -14)
CORTAR = ED.get("cortar_pausas", True)
WORK = os.path.join(PROJ, "_trabalho")

videos = rot["videos"] if args.todos else [v for v in rot["videos"] if v["id"] in args.video]
if not videos:
    sys.exit("nenhum video selecionado (use --video <id> ou --todos). ids: " + ", ".join(v["id"] for v in rot["videos"]))


def even(x):
    return int(round(x / 2) * 2)


def montar(v):
    vid, take = v["id"], v["take"]
    src = achar_bruto(PROJ, take)
    out = os.path.join(WORK, "takes", vid)
    os.makedirs(os.path.join(out, "seg"), exist_ok=True)
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src]).decode().strip())
    W0, H0 = dims_exibidas(src)          # ja considera rotacao do celular
    print(f"\n=== {vid}  ({take}: {W0}x{H0}, {dur:.1f}s) -> {W}x{H} @ {FPS}fps, velocidade {SPEED}x")

    # ---- transcricao do bruto (limites da fala)
    tr = transcrever(src, os.path.join(WORK, "transcricoes", take + ".json"), LEG)
    wds = [w for sg in tr["segments"] for w in sg.get("words", [])]
    if not wds:
        sys.exit(f"Whisper nao encontrou fala em {take}")

    # ---- fala = complemento dos silencios
    if CORTAR:
        log = subprocess.run(["ffmpeg", "-hide_banner", "-i", src, "-vn", "-ac", "1", "-af", f"silencedetect=noise={SIL_DB}dB:d=0.12", "-f", "null", "-"],
                             capture_output=True, text=True).stderr
        starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)]
        ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
        sil = list(zip(starts, ends + [dur] * (len(starts) - len(ends))))
        speech, cur = [], 0.0
        for a, b in sil:
            if a > cur: speech.append([cur, a])
            cur = b
        if cur < dur: speech.append([cur, dur])
    else:
        speech = [[0.0, dur]]
    # limita entre 1a e ultima palavra (corta ruido antes/depois) + trechos que o usuario/Claude mandou remover
    excl = [(0, max(0, wds[0]["start"] - 0.15)), (wds[-1]["end"] + 0.25, dur + 1)]
    excl += [tuple(map(float, x.split("-"))) for x in v.get("remover", [])]
    speech = [s for s in speech if s[1] - s[0] >= 0.12]
    for ea, eb in excl:
        new = []
        for a, b in speech:
            if b <= ea or a >= eb: new.append([a, b])
            else:
                if a < ea: new.append([a, ea])
                if b > eb: new.append([eb, b])
        speech = [s for s in new if s[1] - s[0] >= 0.12]
    segs = []
    for a, b in speech:
        a, b = max(0, a - PAD), min(dur, b + PAD)
        if segs and a - segs[-1][1] < MIN_GAP: segs[-1][1] = b
        else: segs.append([a, b])

    # ---- enquadramentos (no bruto): base = maior recorte com a proporcao final; punch = base / zoom
    asp = W / H
    if W0 / H0 > asp: bh, bw = H0, H0 * asp
    else: bw, bh = W0, W0 / asp
    casc = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    sc = W0 / 540

    def face_at(t):
        png = os.path.join(out, "seg", "probe.png")
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", src, "-frames:v", "1", "-vf", "scale=540:-2", png])
        g = cv2.cvtColor(cv2.imread(png), cv2.COLOR_BGR2GRAY)
        f = casc.detectMultiScale(g, 1.1, 6, minSize=(40, 40))
        if len(f) == 0: return None
        x, y, w, h = max(f, key=lambda r: r[2] * r[3])
        return (x + w / 2) * sc, (y + h / 2) * sc, h * sc

    info, t_out, last = [], 0.0, None
    lst, lstw = [], []
    for i, (a, b) in enumerate(segs):
        fc = None
        for probe in ((a + b) / 2, a + 0.3, b - 0.3):
            fc = face_at(max(0, probe))
            if fc: break
        fc = fc or last or (W0 / 2, H0 * 0.35, H0 * 0.14)   # sem rosto: centro
        last = fc
        fx, fy, fh = fc
        z = ZOOMS[i % len(ZOOMS)]
        r = (H / W) / (H0 / W0)   # formato final mais "deitado" que o bruto -> o recorte base ja e apertado; suaviza o zoom
        if r < 0.95: z = max(1 + (z - 1) * 0.35, z * r ** 0.5)
        cw, ch = even(bw / z), even(bh / z)
        px = int(max(0, min(W0 - cw, fx - cw / 2))); py = int(max(0, min(H0 - ch, fy - ch * FACE_Y)))
        bw2, bh2 = even(bw), even(bh)
        wx = int(max(0, min(W0 - bw2, fx - bw2 / 2))); wy = int(max(0, min(H0 - bh2, fy - bh2 * 0.40)))
        d = b - a
        fo = max(0, d - 0.015)
        pf, wf = os.path.join(out, "seg", f"p{i:02d}.mov"), os.path.join(out, "seg", f"w{i:02d}.mov")
        vf = f"scale={W}:{H}:flags=lanczos,fps={FPS},eq=contrast=1.04,format=yuv420p"
        # IMPORTANTE: -t depois de CADA saida. Sem isso a 2a saida vai ate o fim do bruto e a tela dividida perde a sincronia.
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.3f}", "-i", src, "-t", f"{d:.3f}",
             "-filter_complex",
             f"[0:v]split=2[v1][v2];[v1]crop={cw}:{ch}:{px}:{py},{vf}[p];[v2]crop={bw2}:{bh2}:{wx}:{wy},{vf}[w];"
             f"[0:a]aresample=48000,afade=t=in:d=0.015,afade=t=out:st={fo:.3f}:d=0.015[a1]",
             "-map", "[p]", "-map", "[a1]", "-t", f"{d:.3f}", "-c:v", "libx264", "-preset", "medium", "-crf", "14", "-c:a", "pcm_s16le", pf,
             "-map", "[w]", "-t", f"{d:.3f}", "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "16", wf])
        lst.append(f"file '{os.path.basename(pf)}'"); lstw.append(f"file '{os.path.basename(wf)}'")
        info.append({"src": [round(a, 3), round(b, 3)], "out": [round(t_out, 3), round(t_out + d / SPEED, 3)],
                     "zoom": z, "rosto_bruto": [round(fx), round(fy), round(fh)],
                     # rosto no wide.mp4, em pixels do video final
                     "faceWide": [round((fx - wx) / bw2 * W), round((fy - wy) / bh2 * H), round(fh / bh2 * H)]})
        t_out += d / SPEED
        print(f"  seg {i}: bruto {a:6.2f}-{b:6.2f} -> video {info[-1]['out']}  zoom {z}x")
    open(os.path.join(out, "seg", "list.txt"), "w").write("\n".join(lst) + "\n")
    open(os.path.join(out, "seg", "listw.txt"), "w").write("\n".join(lstw) + "\n")

    vfx = (f"setpts=PTS/{SPEED}," if SPEED != 1 else "") + f"fps={FPS},tpad=stop_mode=clone:stop_duration={END_HOLD}"
    afx = (f"atempo={SPEED}," if SPEED != 1 else "") + f"highpass=f=80,acompressor=threshold=-20dB:ratio=3:attack=5:release=120:makeup=2,loudnorm=I={LUFS}:TP=-1.5:LRA=9,apad=pad_dur={END_HOLD}"
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", os.path.join(out, "seg", "list.txt"), "-vf", vfx, "-af", afx,
         "-c:v", "libx264", "-preset", "medium", "-crf", "15", "-r", str(FPS), "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", os.path.join(out, "punch.mp4")])
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", os.path.join(out, "seg", "listw.txt"), "-vf", vfx, "-an",
         "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-r", str(FPS), os.path.join(out, "wide.mp4")])
    json.dump({"video": vid, "take": take, "largura": W, "altura": H, "fps": FPS, "velocidade": SPEED,
               "speechEnd": round(t_out, 3), "duration": round(t_out + END_HOLD, 3), "segments": info},
              open(os.path.join(out, "cuts.json"), "w"), indent=1)
    # transcricao do A-roll final (tempos das legendas/animacoes)
    transcrever(os.path.join(out, "punch.mp4"), os.path.join(out, "punch.json"), LEG, forcar=True)
    print(f"  fala termina em {t_out:.2f}s | total {t_out + END_HOLD:.2f}s")


for v in videos:
    montar(v)
