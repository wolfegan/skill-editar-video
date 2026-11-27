"""Funcoes compartilhadas pelos scripts da skill editar-video."""
import glob, json, os, re, subprocess, sys

PASTAS = {"refs": "referencias", "brutos": "videos brutos", "export": "exportação", "work": "_trabalho"}
EXT_VIDEO = (".mov", ".mp4", ".m4v", ".mkv", ".avi", ".webm", ".mts", ".mxf")


def run(cmd):
    subprocess.run(cmd, check=True)


def carregar(proj):
    proj = os.path.abspath(proj)
    work = os.path.join(proj, PASTAS["work"])
    pj, rj = os.path.join(work, "projeto.json"), os.path.join(work, "roteiro.json")
    if not os.path.exists(pj):
        sys.exit(f"faltou {pj} (rode criar_projeto.py e preencha o briefing)")
    cfg = json.load(open(pj, encoding="utf-8"))
    rot = json.load(open(rj, encoding="utf-8")) if os.path.exists(rj) else {"videos": []}
    return proj, cfg, rot


def achar_bruto(proj, take):
    pasta = os.path.join(proj, PASTAS["brutos"])
    if os.path.isfile(os.path.join(pasta, take)):
        return os.path.join(pasta, take)
    achados = [p for p in glob.glob(os.path.join(pasta, take + ".*")) if p.lower().endswith(EXT_VIDEO)]
    if not achados:
        sys.exit(f"bruto '{take}' nao encontrado em {pasta}")
    return achados[0]


def dims_exibidas(src):
    """Largura/altura como o video aparece (ja com a rotacao do celular aplicada pelo ffmpeg)."""
    log = subprocess.run(["ffmpeg", "-hide_banner", "-i", src, "-frames:v", "1", "-vf", "showinfo", "-f", "null", "-"],
                         capture_output=True, text=True, errors="replace").stderr
    m = re.search(r" s:(\d+)x(\d+)", log)
    if not m:
        sys.exit(f"nao consegui ler as dimensoes de {src}")
    return int(m.group(1)), int(m.group(2))


_modelo = {}


def transcrever(media, json_out, leg, forcar=False):
    """Whisper com tempo por palavra. Usa cache em json_out."""
    if os.path.exists(json_out) and not forcar:
        return json.load(open(json_out, encoding="utf-8"))
    import whisper
    nome = leg.get("modelo_whisper", "small")
    if nome not in _modelo:
        print(f"  carregando Whisper '{nome}' (CPU pode levar alguns minutos)...")
        _modelo[nome] = whisper.load_model(nome)
    print(f"  transcrevendo {os.path.basename(media)} ...")
    r = _modelo[nome].transcribe(media, language=leg.get("idioma", "pt"), word_timestamps=True, fp16=False,
                                 initial_prompt=leg.get("vocabulario") or None)
    os.makedirs(os.path.dirname(json_out), exist_ok=True)
    json.dump(r, open(json_out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return r
