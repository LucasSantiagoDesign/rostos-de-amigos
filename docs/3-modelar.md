# 3. Modelar o rosto

A ideia é **mover** os vértices da cabeça do jogo até ela ficar igual à ficha. Aproveitar a malha original mantém animação, cabelo, chapéu e pescoço funcionando.

## Três regras

1. **Não crie nem apague vértices.** Nada de Dyntopo, Remesh, Subdivide, Merge ou modificadores aplicados.
2. **Modele só na shape key com o nome do rosto.** A `Basis` é a cabeça original e precisa ficar intacta.
3. **Não mova, gire nem aumente o objeto.** Use só o modo Sculpt ou Edit.

O exportador avisa se a 1ª ou a 2ª regra for quebrada.

## O arquivo

Abra `rostos/Exemplo/Exemplo.blend`. Ele traz:

| Objeto | O que é |
|---|---|
| `CC_Head_Male_LOD0` | Cabeça, olhos e cílios. É aqui que você trabalha |
| `CC_Teeth_Male_LOD0` | Dentes, também com a shape key do rosto |
| `CC_Body_Male_LOD0` | Corpo, só como referência do pescoço |
| `Camera_Frente`, `Camera_TresQuartos`, `Camera_Perfil` | Mostram a ficha por cima do modelo |

Para olhar por uma câmera, selecione-a e aperte **Ctrl + Numpad 0**. A transparência da ficha fica em *Propriedades da câmera > Background Images > Opacity*.

## 1. Comece pelos controles do jogo

Selecione a cabeça e abra *Object Data Properties > Shape Keys*. As chaves `mod_...` (nariz, mandíbula, bochecha) e `shp_head_...` (formatos prontos) são do próprio jogo. Mexa nos valores até chegar perto da ficha.

Para passar o resultado ao seu rosto:

1. Deixe a chave do rosto em 0 e as outras como você ajustou.
2. No menu da lista (a setinha), escolha **New Shape Key From Mix**.
3. Apague a chave antiga do rosto e dê o nome dela à nova, exatamente igual.
4. Volte as chaves do jogo para 0 e ponha a sua em 1.

Se mexeu na boca ou na mandíbula, repita com os mesmos valores no objeto dos dentes.

## 2. Esculpa

Com a **sua** shape key selecionada na lista, entre em *Sculpt Mode*. Olhos e cílios já vêm protegidos por uma máscara.

- **Grab** resolve quase tudo. Comece com o pincel grande e vá diminuindo.
- **Smooth** (segure Shift) tira ondulações.
- Deixe a simetria em X ligada no começo e desligue no fim, para as diferenças entre os lados.

Trabalhe do geral para o detalhe, sempre conferindo **as 3 câmeras**:

1. Contorno do crânio, mandíbula e queixo.
2. Altura dos olhos, da base do nariz e da boca.
3. Perfil: testa, nariz, lábios e queixo.
4. Largura do nariz, pálpebras e lábios.
5. Orelhas, no perfil e de frente.

Uma vista pode estar perfeita com a outra errada. O perfil é o que mais entrega a semelhança.

## 3. Olhos

O globo ocular precisa encostar por dentro da pálpebra. Se mudou a posição dos olhos:

1. Entre em *Edit Mode* com a sua shape key selecionada.
2. Passe o mouse sobre o globo e aperte **L** para selecionar a peça inteira. Repita na camada de água, na sombra e nos cílios do mesmo lado.
3. Mova tudo junto.

Confira de perto: não pode haver fresta entre olho e pálpebra, e os dois olhos devem ter a mesma profundidade.

## 4. Dentes e pescoço

- Com a boca fechada, nenhum dente pode atravessar o lábio.
- Não mexa na borda de baixo do pescoço, onde ele encontra o corpo. Qualquer mudança ali abre uma fresta.

## 5. Compare de verdade

Renderize pelas 3 câmeras e ponha ao lado da ficha. Compare com a **ficha**, não com as fotos: ela tem o mesmo ângulo do modelo. Amplie olhos, nariz, orelhas e a lateral da bochecha. Espere várias rodadas até ficar bom.

Próximo: [Pele e óculos](4-pele-e-oculos.md)
