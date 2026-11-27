# projeto.json e roteiro.json

Modelos completos em `assets/exemplo/`. Os dois ficam em `<projeto>/_trabalho/`.

## projeto.json (vale para todos os vídeos do projeto)

| Bloco | Campos | Notas |
|---|---|---|
| (topo) | `nome`, `finalidade`, `plataforma`, `publico`, `mensagem`, `cta`, `confirmacoes[]` | `cta` = texto do botão. `confirmacoes` = o que o cliente confirmou (registre!) |
| `formato` | `largura`, `altura`, `fps`, `container` (mp4/mov/webm), `codec` (h264/h265/prores/vp9), `qualidade` (rascunho/boa/alta/maxima) | ver `formatos.md` |
| `edicao` | `velocidade` (1.0–1.15), `cortar_pausas`, `silencio_db` (-35), `pausa_min` (0.28 s), `respiro` (0.07 s), `punch_in` ([1.44, 1.71]), `rosto_altura` (0.37), `segura_final` (2.0 s para o card final), `loudness` (-14), `volume_efeitos`, `musica` (caminho ou null), `volume_musica` | sem rosto (tela, produto): os zooms ficam centrados |
| `legendas` | `idioma`, `modelo_whisper` (small), `vocabulario` (nomes próprios para ajudar o Whisper), `max_palavras` (3), `max_caracteres` (16), `destaques` (regex das palavras na cor da marca), `alertas` (regex das palavras de dor, em vermelho e grandes) | regex casam a palavra inteira, sem pontuação, sem diferenciar maiúsculas |
| `marca` | `nome`, `slogan`, `icone` (nome da lista abaixo) ou `logo` (arquivo), `cor`, `cor_escura`, `cor_alerta`, `fundo`, `painel`, `cartao`, `cor_texto_botao`, `fonte` + `fonte_arquivo` (woff2/ttf, opcional) | cores em hex |
| `juntar` | regras de correção de tokens do Whisper (abaixo) | |
| `cartao_final` | `titulo_html` (use `<em>` para a cor da marca e `<br />`), `subtitulo`, `chips[]` | só coloque nos chips o que estiver confirmado |

### Regras `juntar`

O Whisper às vezes divide ou erra nomes e números. Ajuste as regras **depois de ler** `punch.json` de cada vídeo: a mesma frase sai diferente em takes diferentes.

```json
{"janela": "marc\\w*( (de|do|da))? ex\\w*", "max": 4, "texto": "Marca Exemplo"}
```
`janela` é uma regex aplicada a 1..`max` palavras seguidas (já em minúsculas e sem pontuação). Se casar, elas viram um só token com o texto certo.

```json
{"sequencia": ["^14$", "^\\.?300$", "^barra$", "^2022$"], "min": 2, "texto": "14.300/2022",
 "partes": ["14", "14.300", "14.300/2022", null], "fim_contagem": 1, "sufixo_em": 2}
```
`sequencia` tem uma regex por palavra, e `min` é quantas precisam casar. `partes[i]` é o texto exibido a partir da palavra `i` (null mantém o anterior), o que faz a legenda crescer no ritmo da fala. Na cena `selo`, `fim_contagem` é o índice da palavra em que o contador termina, e `sufixo_em` é a palavra em que o sufixo ("/2022") entra.

Números com `%` separado ("30" "%") são juntados automaticamente.

## roteiro.json (um item por vídeo final)

```json
{"videos": [{"id": "01_Gancho", "take": "IMG_0001", "remover": ["13.80-15.12"], "cenas": [ ... ], "cartao_final": { ... }}]}
```
- **`id`:** vira o nome do arquivo exportado. Use número + gancho, por exemplo `01_VoceSabia_Economize30`.
- **`take`:** nome do bruto, sem extensão.
- **`remover`:** trechos do **bruto** (em segundos) que devem sair, como tropeço ou repetição.
- **`cartao_final`:** opcional; sobrescreve o do projeto só neste vídeo.

### Âncoras de tempo

Qualquer campo de tempo aceita:
- **`"w:regex"`:** início da palavra que casa com a regex. O formato completo é `"w:regex#n+0.2"`: `#n` é a n-ésima ocorrência e `+0.2`/`-0.1` ajusta em segundos.
- **`"e:regex"`:** fim da palavra.
- **um número:** segundos no vídeo final.

A regex casa com a palavra inteira, sem pontuação. Use variantes (`placas?`, `(nós|nos)`). Quando uma âncora falha, `gerar_motion.py` lista as palavras disponíveis.

### Tipos de cena

**Tela cheia (sobre o vídeo):**

| type | Campos | O que faz |
|---|---|---|
| `destaque` | `t`, `end`, `pre`, `numero` + `sufixo` (+ `formato`) **ou** `texto`, `pill` | Número gigante que conta (ex.: 30%) ou frase gigante (ex.: "R$ 0"). Legendas somem enquanto está na tela. Use no gancho |
| `marca` | `t`, `end` | Selo com logo/ícone + nome + slogan no topo, quando a marca é falada |
| `cta` | `t`, `tap` (opcional), `texto` (opcional) | Botão com setas e anel pulsando; a mão toca o botão em `tap` (ancore na palavra "clique"/"botão"/"saiba"). Se não houver CTA falado, ele entra sozinho no card final |

**Painel (tela dividida: painel em cima/esquerda, plano aberto da pessoa embaixo/direita):**

| type | Campos | O que faz |
|---|---|---|
| `alerta` | `kicker`, `titulo`, `rotulo`, `sub`, `prefixo`, `valor`, `sufixo`, `formato`, `tag`, `icone`, `red` | Cartão com valor que sobe; em `red` (palavra de dor) fica vermelho e treme |
| `nega` | `kicker`, `titulo`, `icone`, `marcador` ("✕"), `chips: [{txt, t}]` | Ícone riscado + chips do que a pessoa NÃO precisa (sem obra, sem taxa…) |
| `selo` | `kicker`, `titulo`, `prefixo`, `numero`, `formato`, `sufixo`, `sub`, `count` | Escudo com check + número que conta no ritmo da fala (lei, certificação, garantia) |
| `comparacao` | `kicker`, `titulo`, `antes: {rotulo, valor}`, `depois: {rotulo, valor}`, `prefixo`, `badge`, `formato` | Barras antes x depois + selo de economia. Valores ilustrativos: `kicker: "Simulação"` |
| `lista` | `kicker`, `titulo`, `itens: [{txt, icone, t}]` (2 a 4) | Cards que entram quando cada item é falado (públicos, benefícios, passos) |
| `painel` | `kicker`, `titulo`, `icone`, `texto` (HTML, `<em>` destaca), `sub` | Ícone + frase grande (benefício, prazo, garantia) |

Todas as cenas de painel usam `t` (entrada) e `end` (saída). Cenas de painel próximas (menos de 0,7 s de intervalo) ficam numa única tela dividida. A cena `final` e o `cta` automático são adicionados pelo script.

`formato` do número pode ser `"milhar"` (14.300), `"decimal"` (4,5) ou vazio (inteiro).

**Ícones** (`icone`): raio, solar, escudo, check, x, tesoura, pente, talher, loja, casa, dinheiro, grafico, queda, relogio, estrela, carrinho, telefone, pessoa, ferramenta, contrato, coracao, alvo, foguete. Qualquer outro texto (ex.: um emoji) é desenhado como texto.

Para um tipo de cena novo, adicione a função em `S = {...}` do `assets/motion/template.html`, seguindo o padrão das existentes, e inclua o tipo em `PAINEL` no `gerar_motion.py` se ele usar o painel.
