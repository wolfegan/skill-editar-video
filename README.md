# /editar-video: skill do Claude Code

Skill que **ensina e executa** a edição de vídeos falados (talking head, UGC, criativos de anúncio, Reels/TikTok/Shorts/YouTube) com ferramentas **gratuitas**:

- cortes de pausa e de tropeços, aceleração leve e zoom (punch-in) alternado a cada corte;
- legendas de 1 a 3 palavras, sincronizadas palavra a palavra com o **Whisper**;
- motion graphics em **HyperFrames** (HTML + GSAP): números que contam, tela dividida com o plano aberto, cartões, selo da marca, botão de CTA com toque e card final;
- efeitos sonoros, tratamento de áudio e loudness para redes (-14 LUFS);
- exportação no tamanho, FPS, qualidade e formato escolhidos (MP4 H.264/H.265, MOV ProRes, WebM);
- **verificação automática de sincronia** contra o bruto original antes da entrega;
- estudo de referências com **yt-dlp** (download, ritmo de cortes, folhas de contato, transcrição).

## Instalação

```bash
# 1. clonar na pasta de skills do Claude Code
git clone https://github.com/wolfegan/skill-editar-video.git ~/.claude/skills/editar-video
# Windows (PowerShell):
# git clone https://github.com/wolfegan/skill-editar-video.git "$env:USERPROFILE\.claude\skills\editar-video"

# 2. conferir/instalar as ferramentas (FFmpeg, Node, HyperFrames, Whisper, yt-dlp, OpenCV, NumPy)
python ~/.claude/skills/editar-video/scripts/verificar_ferramentas.py --instalar
```

Requisitos: Python 3.10+ e internet na primeira instalação. Funciona em Windows, macOS e Linux. Sem placa de vídeo, o Whisper roda na CPU.

## Uso

No Claude Code, dentro da pasta do projeto, digite `/editar-video` ou apenas peça "edita esses vídeos para anúncio". O Claude vai:

1. conferir as ferramentas;
2. criar as pastas `referencias/`, `videos brutos/`, `exportação/` e `_trabalho/`;
3. fazer o briefing: dimensão, FPS, qualidade, formato, assunto, finalidade, público, CTA e marca;
4. estudar as referências que você colocar em `referencias/` (arquivos ou links em `links.txt`);
5. montar, legendar, animar, renderizar e **verificar** cada vídeo (1 bruto = 1 vídeo);
6. entregar em `exportação/`, explicando cada etapa em linguagem simples.

## Estrutura

```
SKILL.md                  fluxo e regras (o que o Claude segue)
references/               ferramentas, formatos por plataforma, roteiro/cenas, estilo, lições aprendidas
scripts/                  verificar_ferramentas, criar_projeto, estudar_referencias,
                          montar_take, gerar_motion, renderizar, verificar
assets/motion/            template HyperFrames, GSAP, fonte Inter, efeitos sonoros
assets/exemplo/           projeto.json e roteiro.json de exemplo
```

## Licença

Código e documentação desta skill: [MIT](LICENSE). Os componentes de terceiros abaixo mantêm as próprias licenças.

## Terceiros

- [GSAP](https://gsap.com) (`assets/motion/lib/gsap.min.js`): licença padrão sem custo da GreenSock/Webflow.
- [Inter](https://rsms.me/inter/) (`assets/motion/fonts`): SIL Open Font License 1.1.
- FFmpeg, Whisper, HyperFrames, yt-dlp e OpenCV são instalados à parte e seguem as próprias licenças.
