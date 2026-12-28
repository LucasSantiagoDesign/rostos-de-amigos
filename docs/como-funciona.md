# Como funciona

## O mod

Um arquivo só, [`mod/RostosAmigos.cs`](../mod/RostosAmigos.cs), carregado pelo BepInEx 5 e ligado ao jogo com Harmony.

| Ponto do jogo | O que o mod faz |
|---|---|
| `WardrobeVisual.Apply` (antes) | Desfaz a troca anterior. Passa ao jogo uma **cópia** do visual com o tom de pele do rosto e sem barba. O visual salvo não muda |
| `WardrobeVisual.Apply` (depois) | Troca as malhas `CC_Head_Male_LOD0-3`, `CC_Teeth_Male_LOD0` e `Glasses_LOD0-3`, a textura da pele e a cor dos olhos |
| `CharacterWardrobeApp.Choice` | Desenha os botões antes da opção de corpo |
| `CharacterWardrobeApp.UpdatePreview` | Marca que o boneco é a prévia do guarda-roupa, para usar o rosto escolhido em `eu` |

`RostoEstado` guarda o que foi trocado em cada personagem, para desfazer. Uma vez por segundo o mod relê o `rostos.txt`, se mudou, e pede ao jogo que reaplique o visual de quem está com o rosto errado.

Nenhuma dessas trocas passa pela rede: cada computador decide o que mostrar.

### Compilar

Usa o compilador que já vem no Windows (C# 5) e as DLLs da sua cópia do jogo, com o BepInEx instalado:

```powershell
powershell -ExecutionPolicy Bypass -File mod\compilar.ps1 -Jogo $jogo
```

## As ferramentas

| Arquivo | Roda em | Faz |
|---|---|---|
| `1_extrair.py` | Python | Lê só os blocos necessários do `data.unity3d` e salva malhas (`.npz`) e texturas |
| `2_montar_base.py` | Blender | Junta os vértices que o Unity duplica nas emendas, cria shape keys e câmeras |
| `3_projetar_ficha.py` | Blender | Projeta os painéis na textura, com teste de profundidade e peso pelo ângulo |
| `4_exportar.py` | Blender | Volta à ordem de vértices do Unity, transfere a forma às malhas de longe e grava `malha.bin` |
| `5_ajustar_pele.py` | Python | Iguala as cores de baixa frequência às do jogo e emenda o pescoço |

O Blender e o Unity têm o eixo X invertido entre si, e a ordem dos triângulos também muda. As ferramentas fazem a conversão. A ficha usa projeção ortográfica: cada painel cobre 0,50 m de altura, com centro em Z = 1,645 m.

## Formato do `malha.bin`

Tudo em *little-endian*. Textos são um `int32` com o tamanho, seguido dos bytes em UTF-8.

```
"ROSTO1\0\0"
int32  quantidade de malhas
para cada malha:
  texto    nome (igual ao da malha do jogo)
  int32    N vértices, S submalhas, B ossos
  float32  N×3 posições
  float32  N×3 normais
  float32  N×4 tangentes
  float32  N×2 UV
  int32    N×4 índices dos ossos
  float32  N×4 pesos dos ossos
  float32  B×16 bindposes (linha a linha)
  S vezes: int32 quantidade de índices, int32[] triângulos
  int32    quantidade de ajustes, e os nomes (blend shapes do jogo, gravados vazios)
```

Os blend shapes vão com os mesmos nomes e sem deslocamento: os controles do jogo continuam válidos e não deformam o rosto.

O número de ossos e de submalhas precisa ser igual ao da malha original. Se não for, o mod mantém a original e avisa no log.
