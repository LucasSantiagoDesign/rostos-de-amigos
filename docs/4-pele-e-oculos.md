# 4. Pele e óculos

## Projetar a ficha

Salve e feche o arquivo do Blender. Depois rode, com o mesmo ângulo da etapa 2:

```powershell
& $blender -b rostos/Exemplo/Exemplo.blend --python ferramentas/3_projetar_ficha.py -- --nome Exemplo --ficha rostos/Exemplo/ficha.png --angulo 40
```

O resultado é `rostos/Exemplo/pele_ficha.png`, com 2048×2048. O script junta as 3 vistas, espelha o lado que a ficha não mostra e completa o resto com a pele do jogo.

A projeção só fica boa se a malha estiver bem encaixada na ficha. Se um olho ou a boca aparecer pintado fora do lugar, volte à etapa 3.

## Retocar

A projeção é um ponto de partida. Olhe com atenção:

- **Embaixo do queixo**: nenhuma vista mostra essa parte, então a barba some ali. Clone a barba do lado.
- **Orelhas**: podem pegar um pedaço do fundo da imagem.
- **Lateral do nariz e das bochechas**: é onde uma vista passa para a outra.
- **Sobrancelhas**: precisam estar na textura, porque o mod esconde as do jogo.
- **Pálpebras**: tire restos de cílio e de reflexo.
- **Pintas**: na lateral do rosto elas aparecem espelhadas. Apague do lado errado.

No Blender, troque a imagem do material `M_CC_Head` por `pele_ficha.png` e use *Texture Paint* com o pincel **Clone**. Salve em *Image > Save*. O retoque também pode ser feito no GIMP ou no Photoshop.

## Igualar ao corpo

```powershell
python ferramentas/5_ajustar_pele.py --nome Exemplo --pele rostos/Exemplo/pele_ficha.png --tom 1
```

O script tira a luz da foto, aproxima o tom da pele do jogo e emenda o pescoço, mantendo barba e sinais.

| Opção | Efeito |
|---|---|
| `--tom 0`, `1` ou `2` | Pele do corpo: clara, média ou morena |
| `--forca 0.85` | Quanto aproximar da pele do jogo. Menor mantém mais o tom da ficha |
| `--so-rosto` | Usa orelhas e couro cabeludo do jogo, se os da ficha ficarem ruins |

Peles mais escuras que o tom 2 ainda não têm suporte, porque o jogo usa outras texturas de corpo para elas.

## Cor dos olhos (opcional)

Crie `RostosAmigos/Exemplo/olho.txt` com três números de 0 a 1: vermelho, verde e azul.

- Castanho escuro: `0.27 0.145 0.07`
- Azul: `0.25 0.40 0.55`

## Óculos (opcional)

Se existir um objeto chamado `Oculos_Exemplo` no arquivo do Blender, ele é exportado junto e substitui o óculos do jogo.

1. Modele em volta do rosto já pronto, no tamanho real. Uma armação comum tem uns 14 cm de largura.
2. Dê dois materiais, **nesta ordem**: 1º a lente, 2º a armação.
3. Crie um mapa UV. Ele é usado com `oculos.png`.
4. Junte tudo em um objeto (**Ctrl + J**) com o nome `Oculos_` + nome do rosto.
5. Deixe uns 2 mm de folga entre as hastes e a pele.

Pinte a armação numa imagem e salve em `RostosAmigos/Exemplo/oculos.png`. Para uma cor só, basta uma imagem pequena toda nessa cor. **Sem esse arquivo a armação fica branca.**

A lente usa o vidro do próprio jogo.

Próximo: [Exportar e testar](5-exportar-e-testar.md)
