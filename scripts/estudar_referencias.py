"""
Estuda as referencias de edicao: baixa os links (yt-dlp), mede ritmo de cortes, gera folhas de contato e transcreve.

Uso:  python estudar_referencias.py --projeto "F:/meu projeto" [--sem-transcricao]
Le:   referencias/*.mp4|mov|...  +  referencias/links.txt (um link por linha)
Gera: referencias/_baixados/      videos baixados dos links
      referencias/_analise/<nome>_folha.png   1 quadro a cada ~0,5s (olhe com a ferramenta de imagem)
      referencias/_analise/resumo.json        duracao, formato, cortes/min, tempo medio por plano, inicio da fala, texto falado
Imagens (jpg/png) da pasta referencias sao listadas no resumo para voce abrir e observar (marca, cores, tipografia).
"""
import argparse, glob, json, os, re, subprocess, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

sys.path.insert(0, os.path.dirname(__file__))
from comum import EXT_VIDEO, PASTAS, dims_exibidas   # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--projeto", default=".")
ap.add_argument("--sem-transcricao", action="store_true")
args = ap.parse_args()
REF = os.path.join(os.path.abspath(args.projeto), PASTAS["refs"])
BX, AN = os.path.join(REF, "_baixados"), os.path.join(REF, "_analise")
os.makedirs(BX, exist_ok=True); os.makedirs(AN, exist_ok=True)

# ---- 1. baixar links
lk = os.path.join(REF, "links.txt")
links = [l.strip() for l in open(lk, encoding="utf-8")] if os.path.exists(lk) else []
for url in [l for l in links if l and not l.startswith("#")]:
    print("baixando", url)
    subprocess.run([sys.executable, "-m", "yt_dlp", "-q", "--no-playlist", "-f", "bv*[height<=1920]+ba/b", "--merge-output-format", "mp4",
                    "-o", os.path.join(BX, "%(title).60s [%(id)s].%(ext)s"), url], check=False)

vids = [p for p in glob.glob(os.path.join(REF, "*")) + glob.glob(os.path.join(BX, "*")) if p.lower().endswith(EXT_VIDEO)]
imgs = [p for p in glob.glob(os.path.join(REF, "*")) if p.lower().endswith((".jpg", ".jpeg", ".png", ".webp"))]
modelo = None
resumo = {"videos": [], "imagens": imgs}
for p in vids:
    nome = os.path.splitext(os.path.basename(p))[0]
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]).decode().strip())
    fps = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=avg_frame_rate", "-of", "csv=p=0", p]).decode().strip()
    w, h = dims_exibidas(p)
    # cortes = trocas de cena
    log = subprocess.run(["ffmpeg", "-hide_banner", "-i", p, "-vf", "select='gt(scene,0.32)',showinfo", "-an", "-f", "null", "-"], capture_output=True, text=True).stderr
    cortes = [round(float(x), 2) for x in re.findall(r"pts_time:([\d.]+)", log)]
    planos = [b - a for a, b in zip([0] + cortes, cortes + [dur])]
    # folha de contato
    step = max(0.5, dur / 48)
    cols = 8 if h >= w else 5
    rows = int(min(48, dur / step) // cols) + 1
    folha = os.path.join(AN, f"{nome[:50]}_folha.png")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", p, "-vf", f"fps=1/{step},scale={'200:-2' if h >= w else '320:-2'},tile={cols}x{rows}", "-frames:v", "1", folha])
    item = {"arquivo": p, "duracao_s": round(dur, 2), "formato": f"{w}x{h}", "fps": fps, "cortes": len(cortes),
            "cortes_por_min": round(len(cortes) / dur * 60, 1), "plano_medio_s": round(sum(planos) / len(planos), 2),
            "tempos_corte": cortes[:80], "folha": folha, "quadro_a_cada_s": round(step, 2)}
    if not args.sem_transcricao:
        try:
            import whisper
            modelo = modelo or whisper.load_model("base")
            r = modelo.transcribe(p, fp16=False)
            item["idioma"], item["fala"] = r.get("language"), r["text"].strip()
            item["inicio_fala_s"] = round(r["segments"][0]["start"], 2) if r["segments"] else None
            item["palavras_por_min"] = round(len(r["text"].split()) / dur * 60)
        except Exception as e:
            item["fala"] = f"(sem transcricao: {e})"
    resumo["videos"].append(item)
    print(f"- {nome[:60]}: {dur:.1f}s {w}x{h} {item['cortes_por_min']} cortes/min, plano medio {item['plano_medio_s']}s")
json.dump(resumo, open(os.path.join(AN, "resumo.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("\nresumo:", os.path.join(AN, "resumo.json"))
print("imagens de referencia:", len(imgs))
