# 2. Ficha de referência

A ficha é uma imagem com 3 painéis iguais: **frente**, **3/4** e **perfil**. Ela serve de molde para esculpir e de fonte para pintar a pele. Modelar direto por fotos soltas é bem mais difícil, porque cada uma tem um ângulo, uma lente e uma luz diferentes.

![Ficha de exemplo, com um rosto fictício](img/ficha_exemplo.png)

## O que ela precisa ter

- Formato 16:9, com 3 painéis da mesma largura e sem texto.
- O nariz apontando para a **esquerda** no 3/4 e no perfil.
- Olhos na mesma altura nos 3 painéis.
- Cabeça do mesmo tamanho e na mesma posição do `boneco_do_jogo.png`. As ferramentas usam esse enquadramento.
- Sem cabelo e sem óculos, que são peças separadas no jogo.
- Luz uniforme, sem sombras marcadas. Expressão neutra e boca fechada.

## Fotos

Peça autorização à pessoa. O ideal é ter 3 ou mais fotos:

- uma de frente e uma de perfil, com o rosto inteiro;
- tiradas de longe com zoom. Selfie de perto aumenta o nariz e esconde as orelhas;
- com luz de janela, sem filtro de beleza;
- se a pessoa usa óculos, algumas com e outras sem.

## Gerar com IA

Este é um caminho que funcionou, com um gerador de imagens que aceita fotos de referência (foi usado o Gemini). **As fotos são enviadas ao serviço**, então a pessoa precisa concordar com isso também.

Fazer em duas etapas dá mais semelhança do que pedir tudo de uma vez.

**Primeiro pedido.** Anexe as fotos e descreva a pessoa com detalhes, no lugar dos colchetes:

> These photos show the same man, my friend. Generate a wide 16:9 image: a photographic identity turnaround of him with exactly 3 equally sized panels side by side, eyes on the same horizontal line: (1) front view, (2) three-quarter view turned 40 degrees with his nose pointing to the left, (3) true 90-degree side profile facing left. The most important thing is likeness: his friends must recognize him instantly. Treat this as re-photographing the same person, not as designing a character. Keep his exact face from the photos: [face shape, forehead, brows, eyelids, eye color, nose, lips, jaw, beard, skin, marks]. Keep his asymmetries, hair and glasses. Do not beautify, do not slim the face, do not open the eyes wide. Correct only the lens: as if taken from 2 meters with an 85mm lens, head level. Plain gray t-shirt, flat even soft light, plain mid-gray background, no text.

Mostre o resultado a quem conhece a pessoa. Se não estiver parecido, corrija agora: nenhum ajuste posterior conserta uma ficha errada.

**Segundo pedido**, na mesma conversa:

> Perfect likeness, keep this exact face. Edit this last image with only two changes in all three panels: (1) remove the glasses completely, including reflections and shadows, showing the same eyes, eyelids, brows and nose bridge behind them; (2) shave the scalp hair to a smooth bare scalp, same skin tone, with the real skull size under the hair and both ears visible. Everything else must stay pixel-aligned and identical: same face, framing, pose, background and light. Do not beautify. No text.

**Terceiro pedido**, para acertar o enquadramento. Anexe o `boneco_do_jogo.png`:

> The attached sheet is the 3D character from the game. Reframe your last image to match it precisely: same head size, same head position, same eye line and same framing in each panel. Do not change the face. No text.

Guarde a versão com óculos para copiar a armação na etapa 4.

## Confira o ângulo do meio

A IA costuma errar o ângulo do 3/4: pedindo 40°, já saíram 25°. Se a ficha não encaixar na próxima etapa, teste outro valor em `--angulo`, entre 20 e 45.

Salve a imagem como `rostos/Exemplo/ficha.png` e coloque no arquivo do Blender:

```powershell
& $blender -b --python ferramentas/2_montar_base.py -- --nome Exemplo --ficha rostos/Exemplo/ficha.png --angulo 40
```

Pode repetir esse comando com outro ângulo ou outra ficha: ele troca as câmeras e mantém o que você já modelou.

## Sem IA

Funciona também com fotos reais de frente, 3/4 e perfil. Monte os 3 painéis num editor de imagens, apague o fundo e alinhe com o `boneco_do_jogo.png`.

Próximo: [Modelar](3-modelar.md)
