"""
Gera o projeto HyperFrames de cada video:  roteiro.json + projeto.json + cuts.json + punch.json  ->  _trabalho/takes/<id>/proj/index.html

Uso:  python gerar_motion.py --projeto "F:/meu projeto" [--video ID ...]
Imprime legendas e cenas com os tempos resolvidos (confira antes de renderizar).

Ancoras de tempo (em qualquer campo de cena):  "w:regex[#n][+/-seg]" = INICIO da n-esima palavra que casa com a regex
                                               "e:regex[#n][+/-seg]" = FIM dela.   (numeros puros = segundos)
"""
import argparse, json, os, re, shutil, statistics, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

sys.path.insert(0, os.path.dirname(__file__))
from comum import carregar   # noqa: E402

SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(SKILL, "assets", "motion")
PAINEL = ("alerta", "nega", "selo", "comparacao", "lista", "painel")

ap = argparse.ArgumentParser()
ap.add_argument("--projeto", default=".")
ap.add_argument("--video", action="append", default=[])
args = ap.parse_args()
PROJ, cfg, rot = carregar(args.projeto)
WORK = os.path.join(PROJ, "_trabalho")
LEG, MARCA = cfg.get("legendas", {}), cfg.get("marca", {})
DEST = re.compile(LEG.get("destaques", r"^$"), re.I)
ALERT = re.compile(LEG.get("alertas", r"^$"), re.I)
MAXW, MAXC = LEG.get("max_palavras", 3), LEG.get("max_caracteres", 16)


def clean(w):
    return re.sub(r"[.,!?;:]+$", "", w)


def norm(w):
    return clean(w.strip()).lower()


# ------------------------------------------------------------------ tokens
def load_tokens(vid):
    d = json.load(open(os.path.join(WORK, "takes", vid, "punch.json"), encoding="utf-8"))
    raw = [{"w": w["word"].strip(), "s": w["start"], "e": w["end"]} for seg in d["segments"] for w in seg.get("words", []) if w["word"].strip()]
    regras = cfg.get("juntar", [])
    out, i = [], 0
    while i < len(raw):
        t = dict(raw[i]); nxt = raw[i + 1] if i + 1 < len(raw) else None
        feito = False
        # 1) numero + "%" separado
        if re.fullmatch(r"\d+", t["w"]) and nxt and nxt["w"].startswith("%"):
            t["w"] += nxt["w"]; t["e"] = nxt["e"]; i += 1; feito = True
        # 2) regras do projeto (nomes de marca mal ouvidos, numeros falados em partes...)
        for r in ([] if feito else regras):
            if "sequencia" in r:   # lista de regex, uma por palavra; "partes" = texto exibido a partir de cada palavra
                seq, mn = r["sequencia"], r.get("min", len(r["sequencia"]))
                k = 0
                while k < len(seq) and i + k < len(raw) and re.fullmatch(seq[k], norm(raw[i + k]["w"]), re.I):
                    k += 1
                if k < mn: continue
                grupo = raw[i:i + k]
                partes = r.get("partes") or []
                pts = [(partes[j], grupo[j]["s"]) for j in range(min(k, len(partes))) if partes[j]]
                t = {"w": r["texto"] if k == len(seq) or not pts else pts[-1][0],
                     "s": grupo[0]["s"], "e": grupo[-1]["e"], "marcos": [(g["s"], g["e"]) for g in grupo]}
                if len(pts) > 1: t["parts"] = pts
                punct = re.findall(r"[.,!?]+$", grupo[-1]["w"]); t["w"] += punct[0] if punct else ""
                t["regra"] = r; i += k - 1; feito = True; break
            if "janela" in r:      # regex sobre 1..N palavras juntas (ex.: "marcia exemplo" -> "Marca Exemplo")
                for n in range(r.get("max", 4), 0, -1):
                    if i + n > len(raw): continue
                    txt = " ".join(norm(x["w"]) for x in raw[i:i + n])
                    if re.fullmatch(r["janela"], txt, re.I):
                        punct = re.findall(r"[.,!?]+$", raw[i + n - 1]["w"])
                        t = {"w": r["texto"] + (punct[0] if punct else ""), "s": raw[i]["s"], "e": raw[i + n - 1]["e"]}
                        i += n - 1; feito = True; break
                if feito: break
        out.append(t); i += 1
    return out


def resolve(v, toks):
    if isinstance(v, (int, float)): return float(v)
    m = re.fullmatch(r"([we]):(.+?)(?:#(\d+))?([+-][\d.]+)?", v)
    kind, pat, n, off = m.group(1), m.group(2), int(m.group(3) or 1), float(m.group(4) or 0)
    hits = [t for t in toks if re.fullmatch(pat, clean(t["w"]), re.I)]
    if len(hits) < n:
        sys.exit(f"ancora nao encontrada: {v}\n  palavras disponiveis: {[t['w'] for t in toks]}")
    return round(hits[n - 1]["s" if kind == "w" else "e"] + off, 3), hits[n - 1]


def deep_resolve(x, toks):
    if isinstance(x, str) and re.match(r"^[we]:", x): return resolve(x, toks)[0]
    if isinstance(x, list): return [deep_resolve(y, toks) for y in x]
    if isinstance(x, dict): return {k: deep_resolve(y, toks) for k, y in x.items()}
    return x


def hex2rgba(h, a):
    h = h.lstrip("#"); r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4)); return f"rgba({r},{g},{b},{a})"


# ------------------------------------------------------------------ layout por proporcao
def layout(W, H, wide_face):
    Hd = 1080 * H / W
    L = {"Hd": round(Hd, 2), "k": W / 1080}
    fx, fy, fh = (c * 1080 / W for c in wide_face)   # rosto em unidades de design
    if W / H > 1.1:   # paisagem: painel a esquerda, pessoa a direita
        p = min(540 / 1080, Hd / 880)
        L.update(split="lateral", seam=540, pl=0, pt=0, pw=540, ph=Hd, fl=(540 - 1080 * p) / 2, ft=(Hd - 880 * p) / 2, p=p,
                 sl=538, st=0, sw=4, sh=Hd, sdir="180deg", capY=0.80 * Hd, capSplit=0, capSplitX=270, capCta=-0.06 * Hd,
                 o=max(0.45, min(1, Hd / 1920 * 1.6)), fBig=0.26, fBrand=0.08, fCta=0.60, fEndBrand=0.07, fEndHead=0.27, fEndChips=0.50)
        L["wideD"] = round(max(0, min(540, 810 - fx)))
        L["oc"] = max(0.55, L["o"])
    else:             # retrato/quadrado: painel em cima, pessoa embaixo
        seam = round(0.458 * Hd); p = seam / 880
        L.update(split="vertical", seam=seam, pl=0, pt=0, pw=1080, ph=seam, fl=(1080 - 1080 * p) / 2, ft=0, p=p,
                 sl=0, st=seam - 2, sw=1080, sh=4, sdir="90deg", capY=0.588 * Hd, capSplit=-0.0573 * Hd, capSplitX=0, capCta=-0.073 * Hd,
                 o=max(0.45, min(1, Hd / 1920 * 1.15)), fBig=0.573, fBrand=0.151, fCta=0.5625, fEndBrand=0.172, fEndHead=0.29, fEndChips=0.47)
        # rosto do plano aberto a ~45% da area de baixo, sem deixar o queixo sair da tela
        alvo = seam + 0.45 * (Hd - seam)
        alvo = min(alvo, Hd * 0.97 - 0.75 * fh)
        L["wideD"] = round(max(0, min(0.448 * Hd, alvo - fy)))
        if Hd < 1500:   # 4:5 e 1:1: rosto ocupa o alto do quadro -> selo da marca encostado no topo
            L["fBrand"] = 0.035
        L["oc"] = max(0.6, L["o"])
    return L


def css_vars(L, M):
    px = lambda k: f"{L[k]:.2f}px"
    acc, deep = M.get("cor", "#3bea62"), M.get("cor_escura") or M.get("cor", "#13a83a")
    v = {"--Hd": f"{L['Hd']}", "--k": f"{L['k']}", "--pl": px("pl"), "--pt": px("pt"), "--pw": px("pw"), "--ph": px("ph"),
         "--fl": px("fl"), "--ft": px("ft"), "--p": f"{L['p']:.4f}", "--sl": px("sl"), "--st": px("st"), "--sw": px("sw"), "--sh": px("sh"),
         "--sdir": L["sdir"], "--capY": px("capY"), "--o": f"{L['o']:.3f}", "--oc": f"{L['oc']:.3f}",
         "--fBig": L["fBig"], "--fBrand": L["fBrand"], "--fCta": L["fCta"], "--fEndBrand": L["fEndBrand"], "--fEndHead": L["fEndHead"], "--fEndChips": L["fEndChips"],
         "--acc": acc, "--acc-deep": deep, "--alert": M.get("cor_alerta", "#ff4d4d"), "--ground": M.get("fundo", "#070a08"),
         "--panel": M.get("painel", "#0c110e"), "--card": M.get("cartao", "#121a15"), "--ink": M.get("cor_texto_botao", "#04150a"),
         "--font": f'"{M.get("fonte", "Inter")}"'}
    return "\n".join(f"        {k}: {val};" for k, val in v.items())


# ------------------------------------------------------------------ build
def build(v):
    vid = v["id"]
    tdir = os.path.join(WORK, "takes", vid)
    cuts = json.load(open(os.path.join(tdir, "cuts.json")))
    W, H = cuts["largura"], cuts["altura"]
    toks = load_tokens(vid)
    speech_end, dur = cuts["speechEnd"], cuts["duration"]

    scenes = []
    for s in v.get("cenas", []):
        s = deep_resolve(dict(s), toks)
        if s["type"] == "selo" and isinstance(s.get("count"), float):
            # numero falado em partes: contador termina quando a fala do numero termina; sufixo entra quando e falado
            tk = next((t for t in toks if "marcos" in t and abs(t["s"] - s["count"]) < 0.05), None)
            if tk:
                r, mk = tk["regra"], tk["marcos"]
                fi = r.get("fim_contagem")
                if fi is not None and fi < len(mk): s.setdefault("countDur", round(max(0.45, mk[fi][1] - s["count"] - 0.05), 3))
                si = r.get("sufixo_em")
                if si is not None and si < len(mk): s.setdefault("sufixoT", round(mk[si][0], 3))
        scenes.append(s)
    end_t = round(speech_end + 0.08, 3)
    scenes.append({"type": "final", "t": end_t})
    if not any(s["type"] == "cta" for s in scenes):
        scenes.append({"type": "cta", "t": end_t + 0.35})
    for s in scenes:
        s.setdefault("end", dur)

    # ---- legendas (1-3 palavras, quebra em pontuacao/pausa/palavra de alerta)
    hide = [(s["t"], s["end"]) for s in scenes if s["type"] == "destaque"] + [(end_t, dur + 1)]
    chunks, cur = [], []
    for k, t in enumerate(toks):
        prev = toks[k - 1] if k else None
        brk = (not cur or len(cur) >= MAXW or len(" ".join(x["w"] for x in cur + [t])) > MAXC
               or re.search(r"[.,?!]$", prev["w"]) or t["s"] - prev["e"] > 0.2
               or ALERT.match(clean(t["w"])) or ALERT.match(clean(prev["w"])) or re.match(r"^\d+%", t["w"])
               or " " in t["w"] or " " in prev["w"] or "parts" in t or "parts" in prev)
        if cur and brk: chunks.append(cur); cur = []
        cur.append(t)
    if cur: chunks.append(cur)

    def fmt(x, txt=None):
        w = txt or (x["w"] if x["w"].endswith("?") else clean(x["w"]))
        return f'<span class="g">{w}</span>' if DEST.match(clean(x["w"])) or txt else w

    caps = []
    for k, c in enumerate(chunks):
        s = c[0]["s"]
        nxt = chunks[k + 1][0]["s"] if k + 1 < len(chunks) else 1e9
        e = min(nxt, c[-1]["e"] + 0.35)
        if any(a - 0.05 <= s < b for a, b in hide): continue
        e = min([e] + [a for a, b in hide if a > s])
        if e - s < 0.1: e = s + 0.1
        pk = next((j for j, x in enumerate(c) if "parts" in x), None)
        if pk is not None:   # numero falado em partes: legenda cresce junto com a fala
            pre = [fmt(x) for x in c[:pk]]
            steps = ([(" ".join(pre), s)] if pre else []) + [(" ".join(pre + [fmt(c[pk], txt)]), ts) for txt, ts in c[pk]["parts"]]
            for j, (h, st) in enumerate(steps):
                caps.append({"s": round(st, 3), "e": round(steps[j + 1][1] if j + 1 < len(steps) else e, 3), "html": h, "red": False})
            continue
        caps.append({"s": round(s, 3), "e": round(e, 3), "html": " ".join(fmt(x) for x in c),
                     "red": bool(ALERT.match(clean(c[0]["w"])) and len(c) == 1)})

    # ---- tela dividida
    panel = sorted([s for s in scenes if s["type"] in PAINEL], key=lambda s: s["t"])
    splits = []
    for s in panel:
        a, b = round(s["t"] - 0.2, 3), s["end"]
        if splits and a - splits[-1][1] < 0.7: splits[-1][1] = max(splits[-1][1], b)
        else: splits.append([max(0.0, a), b])
    fw = [seg["faceWide"] for seg in cuts["segments"]]
    face = (statistics.median(f[0] for f in fw), statistics.median(f[1] for f in fw), statistics.median(f[2] for f in fw))
    L = layout(W, H, face)
    cut_times = [seg["out"][0] for seg in cuts["segments"][1:]]
    cut_times = [t for t in cut_times if t < end_t - 0.2 and not any(a - 0.1 <= t <= b + 0.6 for a, b in splits)]

    # ---- efeitos sonoros
    sfx = []
    def add(f, t, vol): sfx.append((f, round(max(0, t), 3), vol))
    for a, b in splits:
        add("whoosh", a - 0.15, 0.32); add("whoosh", b - 0.1, 0.28)
    for s in scenes:
        T = s["type"]
        if T == "destaque": add("pop" if s.get("numero") is not None else "boom", s["t"] - 0.02, 0.5)
        if T == "marca": add("pop", s["t"], 0.45)
        if T == "alerta":
            for k in range(4): add("tick", s["t"] + 0.35 + k * 0.15, 0.22)
            if "red" in s: add("boom", s["red"], 0.5)
        if T == "nega":
            for c in s.get("chips", []): add("pop", c["t"], 0.33)
        if T == "selo": add("ding", s.get("sufixoT") or (s.get("count", s["t"] + 0.5) + s.get("countDur", 0.8)), 0.28)
        if T == "comparacao": add("pop", s["t"] + 0.75, 0.45)
        if T == "lista":
            for it in s.get("itens", []): add("pop", it.get("t", s["t"]), 0.33)
        if T == "painel": add("pop", s["t"] + 0.25, 0.4)
        if T == "cta":
            add("whoosh", s["t"] - 0.15, 0.32)
            if "tap" in s: add("tap", s["tap"], 0.6); add("ding", s["tap"] + 0.02, 0.28)
        if T == "final": add("whoosh", s["t"] - 0.15, 0.32); add("boom", s["t"] + 0.05, 0.4); add("ding", s["t"] + 0.9, 0.22)
    vol = cfg.get("edicao", {}).get("volume_efeitos", 1.0)
    lens = {"whoosh": 0.5, "pop": 0.3, "tick": 0.06, "boom": 0.6, "tap": 0.12, "ding": 0.9}
    audio = [f'      <audio id="sfx{i:02d}" src="assets/{f}.wav" data-start="{t}" data-duration="{lens[f]}" data-volume="{round(vv * vol, 3)}"></audio>'
             for i, (f, t, vv) in enumerate(sorted(sfx, key=lambda x: x[1])) if t < dur - 0.05]
    musica = cfg.get("edicao", {}).get("musica")
    if musica:   # trilha de fundo (arquivo em referencias/ ou caminho absoluto), baixa sob a voz
        audio.append(f'      <audio id="trilha" src="assets/trilha{os.path.splitext(musica)[1]}" data-start="0" data-duration="{dur}" data-volume="{cfg["edicao"].get("volume_musica", 0.12)}"></audio>')

    final = dict(cfg.get("cartao_final", {})); final.update(v.get("cartao_final", {}))
    marca = {"nome": MARCA.get("nome", ""), "slogan": MARCA.get("slogan", ""), "icone": MARCA.get("icone", "raio"),
             "logo": ("assets/logo" + os.path.splitext(MARCA["logo"])[1]) if MARCA.get("logo") else None}
    spec = {"dur": dur, "caps": caps, "scenes": scenes, "splits": splits, "wideD": L["wideD"], "cuts": cut_times,
            "layout": {k: L[k] for k in ("split", "seam", "capSplit", "capSplitX", "capCta")}, "marca": marca, "final": final,
            "ctaTexto": cfg.get("cta", "Saiba mais"),
            "cores": {"alert": MARCA.get("cor_alerta", "#ff4d4d"), "alert60": hex2rgba(MARCA.get("cor_alerta", "#ff4d4d"), 0.6), "alert35": hex2rgba(MARCA.get("cor_alerta", "#ff4d4d"), 0.35)}}
    fontface = ""
    if MARCA.get("fonte_arquivo"):   # fonte propria da marca (woff2/ttf/otf)
        fontface = f'      @font-face {{ font-family: "{MARCA.get("fonte", "Marca")}"; src: url("fonts/marca{os.path.splitext(MARCA["fonte_arquivo"])[1]}"); }}'
    html = open(os.path.join(ASSETS, "template.html"), encoding="utf-8").read()
    html = (html.replace("__SPEC__", json.dumps(spec, ensure_ascii=False)).replace("__DUR__", str(dur)).replace("__AUDIO__", "\n".join(audio))
            .replace("__VARS__", css_vars(L, MARCA)).replace("__FONTFACE__", fontface).replace("__W__", str(W)).replace("__H__", str(H)))

    proj = os.path.join(tdir, "proj")
    os.makedirs(os.path.join(proj, "assets"), exist_ok=True)
    for sub in ("fonts", "lib"):
        shutil.copytree(os.path.join(ASSETS, sub), os.path.join(proj, sub), dirs_exist_ok=True)
    shutil.copy(os.path.join(ASSETS, "hyperframes.json"), proj)
    for f in lens:
        shutil.copy(os.path.join(ASSETS, "sfx", f + ".wav"), os.path.join(proj, "assets"))
    for f in ("punch.mp4", "wide.mp4"):
        shutil.copy(os.path.join(tdir, f), os.path.join(proj, "assets", f))

    def arq(p):   # caminho relativo ao projeto ou absoluto
        return p if os.path.isabs(p) else os.path.join(PROJ, p)
    if MARCA.get("logo"): shutil.copy(arq(MARCA["logo"]), os.path.join(proj, marca["logo"]))
    if MARCA.get("fonte_arquivo"): shutil.copy(arq(MARCA["fonte_arquivo"]), os.path.join(proj, "fonts", "marca" + os.path.splitext(MARCA["fonte_arquivo"])[1]))
    if musica: shutil.copy(arq(musica), os.path.join(proj, "assets", "trilha" + os.path.splitext(musica)[1]))
    open(os.path.join(proj, "index.html"), "w", encoding="utf-8").write(html)

    print(f"\n[{vid}] {W}x{H} dur={dur}s  tela dividida={splits}  layout={L['split']}")
    for c in caps: print(f"   {c['s']:6.2f}-{c['e']:6.2f} {'ALERTA ' if c['red'] else ''}{re.sub('<[^>]+>', '*', c['html'])}")
    for s in scenes: print("   cena", {k: s[k] for k in s if k not in ("kicker",)})


sel = [v for v in rot["videos"] if not args.video or v["id"] in args.video]
if not sel: sys.exit("nenhum video em roteiro.json")
for v in sel:
    build(v)
