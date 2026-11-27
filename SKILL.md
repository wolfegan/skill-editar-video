---
name: editar-video
description: Edita vídeos falados (talking head, UGC, depoimento, criativo de anúncio, Reels/TikTok/Shorts/YouTube) de ponta a ponta com ferramentas gratuitas, ensinando o usuário enquanto executa. Cortes de pausa, zoom (punch-in), legendas palavra a palavra com Whisper, motion graphics com HyperFrames, tela dividida, efeitos sonoros, CTA, card final e exportação no tamanho, FPS e formato escolhidos, com verificação de sincronia antes da entrega. Use sempre que o usuário quiser editar, cortar, legendar, animar ou exportar vídeos, montar criativos para tráfego pago (Meta Ads, TikTok Ads, Google), transformar gravações brutas em vídeos prontos, estudar referências de edição, ou digitar /editar-video, mesmo que não cite as ferramentas pelo nome.
---

# Editar vídeo: ensina e executa

Esta skill transforma gravações brutas em vídeos prontos no padrão "criativo que converte": ritmo rápido, legendas grandes no ritmo da fala, motion graphics que reforçam o que está sendo dito e CTA claro. Ela também ensina o usuário a entender o processo enquanto executa.

## Como se comportar

- **Ensine em poucas linhas.** Antes de cada fase, diga ao usuário em 1 a 3 frases simples o que vai acontecer e por quê (ex.: "Agora vou transcrever a fala com o Whisper. Ele marca o tempo de cada palavra, e é isso que deixa as legendas e animações sincronizadas."). Evite jargão e não faça aula longa. Se o usuário quiser aprender mais, mostre o comando que está rodando e explique as partes. A seção "Comandos para aprender" em `references/ferramentas.md` tem exemplos.
- **Execute de verdade.** Rode os scripts você mesmo. Só peça ao usuário o que só ele pode fornecer: briefing, arquivos, confirmações de oferta e aprovação.
- **Responda no idioma do usuário.** Os exemplos aqui estão em português do Brasil.
- **Tarefas longas** (montagem, Whisper, render) rodam em segundo plano. Avise quanto tempo levam: num PC simples, cerca de 3 min de montagem e 2 a 3 min de render por vídeo de 20 s em 1080p60. Diga que dá para usar o PC para coisas leves, mas sem mexer nos arquivos do projeto e sem desligar ou deixar entrar em suspensão.

## Regras que não se negociam

Estas regras vieram de correções reais de um cliente. Cada uma evita um problema concreto:

1. **Um bruto = um vídeo.** Cada arquivo em `videos brutos/` vira um vídeo final próprio. Nunca misture takes num vídeo só, a menos que o usuário peça explicitamente. Os takes costumam ser versões diferentes do mesmo roteiro, e o cliente quer testar cada uma.
2. **Sincronia é sagrada.** Imagem, voz, legenda e textos animados precisam andar juntos. O espectador percebe 0,1 s de diferença como "voz dessincronizada". Por isso o `verificar.py` roda antes de toda entrega, e a conferência é feita contra o **bruto original**, não contra arquivos intermediários.
3. **Texto entra quando é falado.** Números e frases longas aparecem progressivamente, no ritmo das palavras (ex.: "14" → "14.300" → "14.300/2022"). Um número inteiro que aparece antes de ser dito parece atraso de áudio.
4. **Tela dividida mostra o plano aberto** (cabeça, tronco e mãos), nunca só o rosto. Os zooms ficam para as partes em tela cheia.
5. **Não invente promessas.**
   - Valores de exemplo aparecem como "Simulação".
   - Condições comerciais (fidelidade, prazos, descontos) precisam ser confirmadas pelo usuário antes da entrega.
   - Liste as que ainda faltam confirmar.
6. **Não destrua nada.**
   - Um render novo só substitui o arquivo antigo depois de terminar sem erro.
   - Nunca apague brutos, referências ou exportações antigas sem perguntar.

## Fluxo

Os scripts ficam em `scripts/` (dentro desta skill). Todos recebem `--projeto <pasta>`; o padrão é a pasta atual. No Windows, rode com `PYTHONIOENCODING=utf-8` para os acentos aparecerem certos. `S` abaixo é o caminho da pasta `scripts` da skill.

### Fase 0: Ferramentas

```bash
python "$S/verificar_ferramentas.py"            # mostra o que tem e o que falta
python "$S/verificar_ferramentas.py" --instalar # instala o que faltar (peça permissão antes)
```

Todas as ferramentas são gratuitas. Explique em uma linha para que serve cada uma:
- **FFmpeg:** cortes, zoom, áudio e conversão.
- **Whisper:** transcrição com tempo de cada palavra.
- **HyperFrames + Node:** motion graphics.
- **yt-dlp:** baixar referências.
- **OpenCV:** acha o rosto para enquadrar.
- **NumPy:** medições de sincronia.

Detalhes e instalação manual estão em `references/ferramentas.md`.

### Fase 1: Pastas do projeto

Pergunte onde fica o projeto (ou use a pasta atual) e rode:

```bash
python "$S/criar_projeto.py" "<pasta do projeto>"
```

O comando cria `referencias/`, `videos brutos/`, `exportação/` e `_trabalho/`, com `projeto.json` e `roteiro.json` copiados dos modelos. Explique para que serve cada pasta. Se o usuário já tiver uma estrutura parecida, use a dele.

### Fase 2: Briefing (o usuário decide)

Use a ferramenta de perguntas (AskUserQuestion) para as escolhas técnicas. Cada opção mostra a recomendação para a finalidade. As tabelas completas estão em `references/formatos.md`:
- **Dimensão:**
  - 1080x1920 (9:16: Reels, TikTok, Shorts, Stories)
  - 1080x1350 (4:5: feed)
  - 1080x1080 (1:1)
  - 1920x1080 (16:9: YouTube)
  - 2160x3840 (4K vertical)
- **FPS:**
  - 30: padrão, mais leve
  - 60: movimento e animações mais fluidos, bom para anúncio
  - 24: cara de cinema
  - Se o bruto tiver menos FPS que o escolhido, avise: o ganho é só nas animações.
- **Qualidade:** boa, alta (recomendada) ou máxima. A diferença é o tamanho do arquivo contra o detalhe.
- **Formato:**
  - MP4 H.264: universal e recomendado.
  - MP4 H.265: metade do tamanho, mas alguns players antigos não tocam.
  - MOV ProRes: para continuar editando em outro programa.
  - WebM: para web.

Depois peça, em texto livre, o que só o usuário sabe:
- **Sobre o vídeo:** assunto, mensagem principal e a oferta.
- **Finalidade:** anúncio para leads, venda, orgânico, institucional ou outro. Inclua a plataforma e o público.
- **CTA:** o texto do botão e o que a pessoa deve fazer.
- **Marca:** nome, slogan, cores (hex se tiver), logo e fonte. Se houver arquivos, peça para colocá-los em `referencias/`.
- **Confirmações:** condições e números que vão aparecer na tela.

E instrua o usuário:
- **Referências:** coloque vídeos e imagens que você acha bacanas (edição, legendas, motion, marca) em `referencias/`. Links do YouTube, Instagram ou TikTok vão em `referencias/links.txt`, um por linha.
- **Brutos:** coloque as gravações em `videos brutos/`.

Preencha `_trabalho/projeto.json` com tudo isso. O formato do arquivo está em `references/roteiro.md`. Mostre um resumo ao usuário antes de seguir.

### Fase 3: Estudar referências

```bash
python "$S/estudar_referencias.py" --projeto "<pasta>"
```

O script baixa os links e mede o ritmo (cortes por minuto, tempo médio de cada plano). Ele também gera folhas de contato e transcreve.
1. **Olhe as folhas** (`referencias/_analise/*_folha.png`) e as imagens com a ferramenta de leitura de imagem.
2. **Escreva para o usuário uma análise curta:**
   - ritmo;
   - estilo de legenda (tamanho, cor, palavras destacadas);
   - tipos de motion;
   - uso de zoom;
   - paleta;
   - como é o CTA.
3. **Decida o estilo:** parta da base desta skill (`references/estilo.md`) e adapte cores, fonte, ícone ou logo à marca e ao que as referências mostram. Registre em `projeto.json` → `marca`.

### Fase 4: Montagem base (A-roll) e transcrição

Para cada bruto, crie um item em `roteiro.json` → `videos`, com um `id` descritivo (ex.: `01_Gancho_Economize30`) e o `take` (nome do arquivo, sem extensão). Depois rode:

```bash
python "$S/montar_take.py" --projeto "<pasta>" --todos     # ou --video <id>
```

O script faz quatro coisas:
- transcreve o bruto;
- corta pausas e ruídos;
- alterna zooms nos cortes e trata o áudio (compressor e loudness para o alvo da plataforma);
- gera `punch.mp4` (tela cheia), `wide.mp4` (plano aberto, mesmos tempos) e a transcrição final `punch.json`.

Depois:
- **Leia a transcrição do bruto** (`_trabalho/transcricoes/<take>.json`). Se houver tropeço, frase repetida ou "é... ééé", coloque o trecho em `"remover": ["13.80-15.12"]` (segundos do bruto) e rode `montar_take.py` de novo só para esse vídeo.
- **Velocidade 1.1x** (padrão para anúncio) deixa a fala mais dinâmica sem soar acelerada. Pergunte se o usuário prefere 1.0.

### Fase 5: Roteiro de motion

Escreva as cenas de cada vídeo em `roteiro.json` (tipos, campos e âncoras em `references/roteiro.md`) e gere os projetos:

```bash
python "$S/gerar_motion.py" --projeto "<pasta>"
```

- **Ancore cada animação numa palavra real** da transcrição: `"w:palavra"` é o início dela, `"e:palavra"` é o fim. O script imprime as palavras disponíveis quando uma âncora falha. O Whisper escreve diferente em cada take ("placa" ou "placas", "14.300/2022" ou "14.300, 22.000"), então leia as palavras antes de escrever as âncoras e use regex tolerante (`placas?`).
- **Use as regras `juntar`** do `projeto.json` para:
  - nomes de marca mal ouvidos (regra `janela`);
  - números falados em partes (regra `sequencia` com `partes`, que faz a legenda e o contador crescerem no ritmo da fala).
- **Confira a lista impressa** de legendas e cenas: ordem, sobreposições e se cada texto aparece quando é falado.
- **Rode o lint:** `hyperframes lint` dentro de `_trabalho/takes/<id>/proj` deve dar 0 erros.
- **Tire capturas de tela:** `hyperframes snapshot --at t1,t2,... --no-end -o snaps` nos momentos-chave. Olhe o `contact-sheet.jpg`.
- **Corrija antes de renderizar:** texto cortado, texto sobre o rosto, legenda batendo no botão, número inteiro aparecendo antes da hora.

Como montar um bom roteiro de motion está em `references/estilo.md`: gancho nos 2 primeiros segundos, um elemento visual por ideia falada e CTA com o dedo tocando o botão.

### Fase 6: Render

```bash
python "$S/renderizar.py" --projeto "<pasta>" [--rascunho]
```

- **`--rascunho`** faz uma prévia rápida em `_trabalho/previas/`. É útil quando o usuário quer aprovar o estilo antes de esperar o render final.
- **Render final:** vai para `exportação/<id>_<L>x<A>_<fps>fps.<ext>`, no container e codec do `projeto.json`. Rode em segundo plano.
- **PC fraco:** use `--workers 2` (o padrão) se o computador tiver pouca RAM.

### Fase 7: Verificação (obrigatória antes de entregar)

```bash
python "$S/verificar.py" --projeto "<pasta>"
```

O script confere:
- resolução, FPS e codec;
- duração do áudio igual à do vídeo;
- loudness (ex.: -14 LUFS);
- cada trecho contra o bruto, o plano aberto contra o fechado, o áudio final e a imagem final.

Depois, olhe a folha de contato em `_trabalho/verificacao/` com a ferramenta de imagem. Se algo reprovar:
1. Ache a causa. `references/licoes.md` lista as que já aconteceram.
2. Corrija.
3. Renderize de novo.
4. Verifique de novo.

Só entregue com tudo **APROVADO**.

### Fase 8: Entrega

Responda ao usuário com:
- uma tabela com cada arquivo, a duração e o que diz o gancho;
- o que mudou desde a última versão, se for revisão;
- uma lista curta do que ele precisa revisar ou confirmar: claims, simulações, cortes que podem ter ficado secos.

Pergunte antes de apagar versões antigas. Quando o usuário relatar um problema ("no vídeo 01, a partir do segundo 5"):
1. Peça vídeo e segundo, se ele ainda não disse.
2. Meça naquele trecho.
3. Explique a causa em linguagem simples.
4. Corrija o processo, não só o arquivo.

## Arquivos de referência

| Arquivo | Leia quando |
|---|---|
| `references/ferramentas.md` | instalar algo, explicar uma ferramenta ou ensinar comandos ao usuário |
| `references/formatos.md` | escolher dimensão, FPS, qualidade, codec, loudness ou zonas seguras por plataforma |
| `references/roteiro.md` | preencher `projeto.json` e `roteiro.json` (campos, tipos de cena, âncoras, regras `juntar`) |
| `references/estilo.md` | decidir o roteiro de motion e o visual (o que deixou a edição "perfeita") |
| `references/licoes.md` | algo deu errado ou antes da entrega (problemas reais e como evitar) |
| `assets/exemplo/` | modelos de `projeto.json` e `roteiro.json` (caso real, anonimizado como "Marca Exemplo") |
| `assets/motion/template.html` | só se precisar criar um tipo de cena novo ou mudar o layout |
