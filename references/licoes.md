# Lições reais (problemas que já aconteceram e como evitar)

| Sintoma | Causa | Como evitar / corrigir |
|---|---|---|
| "Voz dessincronizada" na tela dividida a partir do 1º corte | No FFmpeg, com duas saídas no mesmo comando, `-t` antes do input/1ª saída **não vale para a 2ª**: o plano aberto ia até o fim do bruto e acumulava atraso | `-t` depois de **cada** saída (já corrigido no `montar_take.py`). `verificar.py` compara a duração dos trechos aberto x fechado |
| "Voz dessincronizada" num número/lei | Legenda e contador mostravam "14.300/2022" inteiro enquanto a pessoa ainda dizia "quatorze…" | Regra `juntar` → `sequencia` com `partes`, e `selo` com `fim_contagem`/`sufixo_em` |
| A medição disse "ok" mas o problema existia | Comparei o vídeo final com um arquivo intermediário que já estava errado | Sempre compare com o **bruto original** e entre as duas versões (aberta x fechada) |
| Vídeo do iPhone saiu deitado ou com enquadramento errado | Bruto vertical gravado como 3840x2160 + rotação nos metadados | `dims_exibidas()` lê o tamanho real depois da rotação (filtro `showinfo`) |
| Âncora não encontrada / animação na palavra errada | O Whisper transcreve diferente em cada take ("placa"/"placas", "14.300/2022"/"14.300, 22.000", nome da marca escrito errado) | Ler `punch.json` antes de escrever âncoras; usar regex tolerante; regras `juntar` |
| Ruído no começo virou um "corte" de 0,2 s | O silencedetect pegou um barulho antes da fala | A fala é limitada entre a 1ª e a última palavra do Whisper |
| Legenda do CTA por cima do botão | A volta da tela dividida mexia na posição da legenda ao mesmo tempo | O CTA espera a tela dividida terminar (`lastB + 0.46`) |
| Número inteiro aparecia antes da contagem ("Lei 0") | A linha ficava visível antes do contador | Elemento escondido até `count - 0.08` |
| Badge "-30%" cobria o valor | Posição fixa | O badge fica dentro da barra do "depois" |
| Elemento da marca encostando no cabelo | Punch-in forte + selo no topo | Conferir nas capturas; se encostar, use um `end` mais curto ou ajuste `--fBrand` |
| Render sem som de algum efeito | `<audio>` sem `id` é ignorado pelo HyperFrames | O gerador já põe ids; não remova |
| Animação "pula" ao arrastar a timeline | Vários `fromTo` no mesmo alvo com `immediateRender` | `ft()` no template: só o 1º fromTo de cada alvo renderiza imediatamente |
| Legenda tremendo ou fora do lugar | Animar `top` em vez de transform | Anime `y`/`scale` (transform), nunca `top`/`left` |
| Pastas `.hf-transaction-*` na exportação | Travas do HyperFrames | `renderizar.py` remove no fim |
| `ModuleNotFoundError` em script próprio | Python `-I` (modo isolado) ignora a pasta do script | Os scripts da skill ajustam o `sys.path`; rode sem `-I` |
| Acentos viram "�" no terminal do Windows | Codificação do console | `PYTHONIOENCODING=utf-8` |
| PowerShell quebrou a lista `--at 1,2,3` | O PowerShell trata vírgula como array | Rode no Bash ou use aspas |
| `-vsync` não reconhecido | Opção removida no FFmpeg novo | Use `-fps_mode` |
| OpenCV sem `CascadeClassifier` | A versão 5 removeu o detector | `pip install "opencv-python-headless<5"` |

## Checklist antes de entregar
1. `verificar.py` com **APROVADO** em todos os vídeos.
2. Folha de contato vista: nada cortado, nada sobre o rosto, legenda legível.
3. Cada claim na tela confirmado (`confirmacoes` no projeto.json) e simulações rotuladas.
4. Nome dos arquivos claro (`<id>_<L>x<A>_<fps>fps.mp4`) e nada antigo apagado sem permissão.
