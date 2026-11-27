"""
Cria a estrutura de pastas de um projeto de video e os arquivos de configuracao iniciais.

Uso:  python criar_projeto.py "F:/clientes/minha marca"
Cria:
  referencias/        videos/imagens que inspiram a edicao + links.txt (um link por linha, baixados com yt-dlp)
  videos brutos/      gravacoes originais (cada arquivo = um video final, salvo instrucao contraria)
  exportação/         videos prontos
  _trabalho/          arquivos intermediarios (projeto.json, roteiro.json, transcricoes, takes, verificacao)
"""
import json, os, shutil, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
proj = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else ".")
for p in ("referencias", "videos brutos", "exportação", "_trabalho"):
    os.makedirs(os.path.join(proj, p), exist_ok=True)
links = os.path.join(proj, "referencias", "links.txt")
if not os.path.exists(links):
    open(links, "w", encoding="utf-8").write("# Cole aqui links de videos de referencia (um por linha). Linhas com # sao ignoradas.\n")
for f in ("projeto.json", "roteiro.json"):
    dst = os.path.join(proj, "_trabalho", f)
    if not os.path.exists(dst):
        shutil.copy(os.path.join(SKILL, "assets", "exemplo", f), dst)
        print("criado (modelo para preencher):", dst)
print("\nEstrutura pronta em", proj)
for p in ("referencias", "videos brutos", "exportação", "_trabalho"):
    n = len([x for x in os.listdir(os.path.join(proj, p)) if not x.startswith(".")])
    print(f"  {p:15s} {n} item(ns)")
