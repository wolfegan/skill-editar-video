# /editar-video: skill do Claude Code

Skill que **ensina e executa** a edição de vídeos falados (talking head, UGC, criativos de anúncio, Reels/TikTok/Shorts/YouTube) com ferramentas **gratuitas**:

- cortes de pausa e de tropeços, aceleração leve e zoom (punch-in) alternado a cada corte;
- legendas de 1 a 3 palavras, sincronizadas palavra a palavra com o **Whisper**;
- motion graphics em **HyperFrames** (HTML + GSAP): números que contam, tela dividida com o plano aberto, cartões, selo da marca, botão de CTA com toque e card final;
- efeitos sonoros, tratamento de áudio e loudness para redes (-14 LUFS);
- exportação no tamanho, FPS, qualidade e formato escolhidos (MP4 H.264/H.265, MOV ProRes, WebM);
- **verificação automática de sincronia** contra o bruto original antes da entrega;
- estudo de referências com **yt-dlp** (download, ritmo de cortes, folhas de contato, transcrição).

## Começo rápido (para quem nunca usou GitHub nem programou)

Você não precisa saber programar nem usar o GitHub. Quem instala tudo é o assistente de IA.

**1. Instale o Claude Code** (uma vez só): siga o guia oficial em https://docs.claude.com/en/docs/claude-code/setup. No Windows, também dá para usar o app desktop do Claude, na aba Code.

**2. Abra o Claude Code** numa pasta qualquer, por exemplo a pasta onde você vai guardar seus vídeos.

**3. Copie e cole este pedido:**

```text
Instale a skill de edição de vídeo deste repositório: https://github.com/wolfegan/skill-editar-video
Siga a seção "Instruções para o assistente de IA" do README. Instale também todas as
ferramentas que ela precisa. Me explique cada passo em linguagem simples, me peça
permissão antes de instalar programas e me avise quando eu puder usar o /editar-video.
```

**4. Quando ele terminar,** feche e abra o Claude Code de novo e cole:

```text
/editar-video Quero editar meus vídeos. Me guie desde o começo.
```

O assistente cria as pastas, explica onde colocar os vídeos e as referências e faz as perguntas do briefing: tamanho, FPS, formato, assunto, finalidade e marca.

**Outros pedidos úteis:**

```text
/editar-video Tenho 3 vídeos gravados no celular para anúncio no Instagram (Reels).
O objetivo é captar contatos de clientes. A marca se chama ___ e as cores são ___.
```
```text
/editar-video Estude as referências da pasta "referencias" e me diga que estilo de edição você vai usar.
```
```text
Atualize a skill editar-video para a versão mais nova do GitHub.
```

### Espaço em disco e tempo

| O quê | Espaço aproximado |
|---|---|
| Ferramentas: Python, FFmpeg, Node.js, HyperFrames com navegador interno, Whisper com modelo de IA, OpenCV, yt-dlp | **cerca de 2,5 a 3 GB** (uma vez só) |
| A própria skill | cerca de 1 MB |
| Cada projeto | cerca de **2,5 vezes o tamanho dos vídeos brutos**: brutos + arquivos de trabalho + vídeos prontos |

Exemplo real: um vídeo de 20 s gravado em 4K no iPhone tem 160 MB de bruto, gera 240 MB de arquivos de trabalho e sai com 28 MB em 1080x1920 60fps. **Reserve pelo menos 5 GB livres** para começar.

- **Primeira instalação:** de 10 a 30 minutos, dependendo da internet. O maior download é o Whisper, com cerca de 1 GB.
- **Edição de cada vídeo de 20 s,** num PC comum sem placa de vídeo: cerca de 3 min de montagem e transcrição, mais 2 a 3 min de render.
- **Computador:** recomendado 8 GB de RAM ou mais. Durante o render, evite programas pesados abertos.

### Onde funciona

| Ferramenta | Funciona? |
|---|---|
| **Claude Code** (terminal, app desktop ou extensão VS Code), no seu computador | ✅ recomendado |
| Codex e outros agentes que leem skills no formato `SKILL.md` | ⚠️ deve funcionar seguindo as instruções abaixo; não testado |
| Claude.ai e apps de chat no navegador | ❌ não processam vídeos nem rodam os programas no seu computador |

## Instruções para o assistente de IA

> Esta seção é para o Claude Code, Codex ou outro agente que vai instalar a skill a pedido do usuário. Explique cada passo em linguagem simples. Peça permissão antes de instalar programas no sistema.

1. **Descubra a pasta de skills** da ferramenta em uso:
   - Claude Code: `~/.claude/skills/editar-video` (no Windows: `%USERPROFILE%\.claude\skills\editar-video`).
   - Outras ferramentas: a pasta de skills de usuário que a documentação delas indicar (no Codex, normalmente `~/.codex/skills/editar-video`).
2. **Baixe o repositório** para essa pasta:
   - **com Git:** `git clone https://github.com/wolfegan/skill-editar-video.git <pasta>`;
   - **sem Git:** baixe https://github.com/wolfegan/skill-editar-video/archive/refs/heads/main.zip e extraia o conteúdo de `skill-editar-video-main/` direto em `<pasta>`. O `SKILL.md` precisa ficar na raiz dela.
   - **Se a pasta já existir:** é uma atualização. Use `git -C <pasta> pull`, ou substitua os arquivos pelos do ZIP.
3. **Garanta o Python 3.10+.** Se faltar, instale:
   - Windows: `winget install Python.Python.3.12`;
   - macOS: `brew install python`;
   - Linux: `sudo apt install python3 python3-pip`.
4. **Instale as ferramentas:** rode `python <pasta>/scripts/verificar_ferramentas.py --instalar`. Ele instala FFmpeg, Node.js, HyperFrames, Whisper, yt-dlp, OpenCV e NumPy. Depois de instalar FFmpeg ou Node, o terminal precisa ser reaberto para o PATH atualizar. Se algo falhar, mostre o erro ao usuário e tente a instalação manual descrita em `references/ferramentas.md`.
5. **Confira** rodando `python <pasta>/scripts/verificar_ferramentas.py` de novo. Tudo deve aparecer como `OK`.
6. **Avise o usuário** que a instalação terminou, que ele deve fechar e reabrir o assistente e que a partir daí pode digitar `/editar-video`.
7. **Não crie projeto nem edite vídeos agora.** Isso começa quando o usuário pedir, seguindo o `SKILL.md`.

## Instalação manual (para quem já usa Git)

```bash
git clone https://github.com/wolfegan/skill-editar-video.git ~/.claude/skills/editar-video
python ~/.claude/skills/editar-video/scripts/verificar_ferramentas.py --instalar
```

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
