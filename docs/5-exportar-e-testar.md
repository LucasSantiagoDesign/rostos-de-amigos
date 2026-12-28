# 5. Exportar e testar

## Exportar

```powershell
& $blender -b rostos/Exemplo/Exemplo.blend --python ferramentas/4_exportar.py -- --nome Exemplo
```

O script cria `RostosAmigos/Exemplo/malha.bin`. As 3 versões simplificadas da cabeça, que o jogo mostra de longe, copiam a deformação sozinhas.

No fim, a pasta `RostosAmigos/Exemplo` deve ter pelo menos `malha.bin` e `pele.png`.

## Colocar no jogo

Com o BepInEx instalado, copie a pasta inteira:

```powershell
Copy-Item RostosAmigos "$jogo\BepInEx\plugins" -Recurse -Force
```

Atenção: isso substitui o `rostos.txt` que estiver lá.

Abra o jogo, vá em **Personalizar personagem > Aparência > Cabeça** e clique no nome do rosto. Para trocar os arquivos do rosto, feche o jogo antes: eles são lidos uma vez só.

## Fotos automáticas

O mod tem um modo de teste que fotografa os rostos no menu e fecha o jogo. Ele não abre save nem partida.

```powershell
Set-Content "$jogo\BepInEx\plugins\RostosAmigos\teste.txt" "teste"
```

Abra o jogo e espere fechar. As fotos ficam em `BepInEx/plugins/RostosAmigos/teste/`, com o ângulo e o nível de detalhe no nome: `Exemplo_40_lod0.png`. Com a palavra `botoes` no lugar de `teste`, ele clica nos botões do guarda-roupa e fotografa a tela.

**Apague o `teste.txt` depois**, senão o jogo fecha sozinho toda vez.

## O que conferir

- Frente, 3/4, perfil e nuca.
- A emenda do pescoço.
- As versões `lod1`, `lod2` e `lod3`. Se o olho furar a pálpebra nas duas últimas, exporte de novo com `--olho-lod2` ou `--olho-lod3` maior.
- Vários cabelos, inclusive raspado, que mostra o couro cabeludo inteiro.

## Enviar aos amigos

Mande um zip com a pasta `RostosAmigos` e estas instruções:

1. Instalar o BepInEx 5 x64 na pasta do jogo.
2. Extrair a pasta `RostosAmigos` em `BepInEx/plugins`.
3. Editar o `rostos.txt` com o próprio rosto e o nome de cada jogador na Steam.

O zip contém o rosto de uma pessoa. Envie só para quem ela concordar e não publique em lugar aberto.
