# O estilo que funcionou (e por quê)

Esta é a base aprovada por um cliente real (empresa de energia): criativos de 17 a 20 s para Meta Ads de captação de leads. Adapte cores e marca, mas mantenha a lógica.

## Ritmo
- **Corte de pausas:**
  - Só pausas acima de ~0,28 s.
  - Deixe ~0,07 s de respiro em cada lado, para o corte não "comer" sílabas.
  - Remova tropeços e repetições pelo `remover`.
- **Velocidade 1.1x:** a fala fica mais enérgica sem parecer acelerada. Para áudio emotivo, depoimento ou público mais velho, use 1.0.
- **Zoom alternado a cada corte:**
  - Varia entre 1,44x e 1,71x, mais uma "batida" de zoom de 6% no corte. Isso esconde o pulo do corte seco e dá energia.
  - No gancho, um empurrão lento (zoom de 5% em 1,6 s).
- **Gancho:** nos primeiros 2 s precisa acontecer algo visual. Pode ser um número grande (`destaque`), uma frase de dor (`alerta`) ou a pergunta do gancho na legenda.

## Legendas
- 1 a 3 palavras por vez, em fonte pesada (800), grandes (80 px em 1080 de largura), com sombra para ler sobre qualquer fundo.
- Entram com um "pop" rápido (0,11 s) e saem na próxima frase. Ficam no terço central, fora das zonas da interface.
- **Destaques:**
  - Palavras-chave (benefício, número, marca, ação) na cor da marca, com brilho.
  - Palavras de dor ("caro") em vermelho, maiúsculas, sozinhas e com tremida.
- **Escondidas** durante números gigantes e no card final, para não disputar atenção.
- **Números longos** crescem no ritmo da fala.

## Motion: uma ideia falada = um elemento visual
- Toda animação começa **na palavra** que ela ilustra (âncora `w:`) e sai quando a ideia termina.
- **Tela dividida:**
  - Corta para o plano aberto da pessoa e desliza: painel em cima, pessoa embaixo.
  - Uma linha brilhante na cor da marca separa as duas partes.
  - Entra e sai com whoosh.
  - Use para explicar (números, comparação, lista). Volte para a tela cheia na emoção, no gancho e no CTA.
- Paleta escura com cor de marca vibrante (ex.: fundo #070a08 + verde #3bea62). Cartões com borda sutil, sombra profunda e grade de fundo leve no painel.
- **Movimento:** entradas com `back.out` (leve "quique"), saídas rápidas (0,2 a 0,25 s), contadores com `power2.out`.

## Efeitos sonoros (baixos, nunca acima da voz)
- **whoosh:** transições de tela.
- **pop:** chips, cards e números.
- **tick:** contagem.
- **boom:** palavra de dor e card final.
- **ding:** confirmação (selo, CTA).
- **tap:** dedo tocando o botão.

## CTA e final
- **CTA falado:** o botão "SAIBA MAIS" (ou o texto do projeto) sobe com setas pulsando para baixo e um anel expandindo. A mão entra e toca o botão na palavra de ação.
- **Card final (~2 s):** fundo desfocado e escurecido, selo da marca, título com o benefício (até 2 linhas), subtítulo e chips de garantias **confirmadas**. O botão continua pulsando.
- **Sem CTA falado:** o botão entra no card final.

## Variações por finalidade
- **Captação de leads e venda:** este estilo completo.
- **Institucional:** velocidade 1.0, menos efeitos sonoros, sem alerta vermelho, cores sóbrias.
- **Educativo e orgânico:** mais cenas `painel`/`lista`, CTA suave ("Siga para mais").
- **Depoimento:** cortes mínimos (mantenha a naturalidade), legendas e um `destaque` com o resultado.
