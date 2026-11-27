# Formatos de exportação

## Dimensão por destino

| Destino | Dimensão | Proporção | Observação |
|---|---|---|---|
| Reels, TikTok, Shorts, Stories, anúncios verticais Meta | **1080x1920** | 9:16 | padrão para criativo de performance |
| Feed Instagram/Facebook (ocupa mais tela que 1:1) | 1080x1350 | 4:5 | bom para anúncio no feed |
| Feed quadrado, LinkedIn | 1080x1080 | 1:1 | |
| YouTube, site, apresentação | 1920x1080 | 16:9 | tela dividida vira lateral (painel à esquerda) |
| Entrega em 4K | 2160x3840 / 3840x2160 | 9:16 / 16:9 | render demora cerca de 4x mais; só vale se o bruto for 4K |

O template se adapta à proporção: painel em cima (retrato e quadrado) ou ao lado (paisagem), com textos escalados. Depois de mudar a proporção, sempre tire capturas e confira o layout.

## Zonas seguras (onde a interface do app cobre o vídeo)

- **9:16 Reels/TikTok:**
  - Evite texto importante nos ~14% de cima (cerca de 270 px) e nos ~35% de baixo (acima de ~1250 px fica seguro).
  - Na direita ficam os botões de curtir: deixe ~120 px livres.
  - O template já respeita isso: legenda em ~59% da altura, CTA em ~56%.
- **4:5 e 1:1:** a margem de 5% em cada lado basta.
- **16:9 YouTube:** a parte de baixo leva a barra do player; legenda em ~80% da altura.

## FPS

| FPS | Quando usar |
|---|---|
| 24 | cara de cinema, institucional |
| 30 | padrão das redes; render mais rápido e arquivo menor |
| 60 | animações e zooms mais fluidos; bom para anúncio. Só faz sentido se o bruto tiver 60 fps (iPhone grava 59,94); senão o ganho fica só no motion |

Mantenha o FPS do bruto ou um múltiplo próximo. Converter 30 → 60 não cria movimento novo na pessoa.

## Qualidade, codec e container

| Escolha | O que é | Quando |
|---|---|---|
| **MP4 + H.264** | universal, toca em tudo | padrão para redes e anúncios |
| MP4 + H.265 (HEVC) | cerca de metade do tamanho na mesma qualidade | arquivos grandes/4K; alguns players antigos não tocam |
| MOV + ProRes HQ | quase sem perda, arquivo enorme | continuar editando em Premiere, DaVinci ou Final Cut |
| WebM (VP9) | formato web aberto | sites |

| `qualidade` | CRF (H.264) | Uso |
|---|---|---|
| rascunho | 28 | prévia rápida |
| boa | 20 | redes, arquivo menor |
| **alta** | 16 | padrão de entrega |
| maxima | 12 | master para arquivar ou reeditar |

O CRF mede a qualidade (quanto menor, melhor e maior o arquivo). Meta e TikTok recomprimem tudo, então "alta" é o suficiente.

## Áudio

- **Loudness:**
  - Redes sociais: **-14 LUFS**, pico ≤ -1 dBTP.
  - YouTube: -14.
  - TV e broadcast: -23.
- **Tratamento padrão:** passa-alta 80 Hz (tira o ronco), compressor leve (voz constante) e loudnorm.
- **Música de fundo** (se o usuário fornecer, com direito de uso): volume 0,10 a 0,15 sob a voz. Nunca use música sem licença em anúncio.
