# Rostos de Amigos

Mod não oficial para **PC Store Simulator Together** que troca a cabeça do personagem pelo rosto de um amigo, com pele, barba e óculos próprios. Este repositório tem o mod, as ferramentas e o passo a passo para fazer um rosto do zero no Blender.

![Botões de rosto na tela Personalizar personagem](docs/img/botoes.png)

> **English:** unofficial BepInEx mod that replaces the player's head with a custom 3D face. It includes the mod source, extraction/export tools and a full Blender guide, in Portuguese. No game files and no real people's faces are included.

## O que o mod faz

- Põe botões com o nome de cada rosto em **Personalizar personagem > Aparência > Cabeça**. O F8 faz o mesmo sem abrir a tela.
- Mostra o rosto de outros jogadores, pelo nome deles na Steam (`rostos.txt`).
- Muda só o visual, no computador de quem instalou. Não altera o save nem envia nada pela rede.
- Funciona só no corpo masculino do jogo.

## Usar o mod

Precisa de uma cópia do jogo no Windows e do [BepInEx 5 (x64)](https://github.com/BepInEx/BepInEx/releases).

1. Baixe `BepInEx_win_x64_5.4.x.zip` e extraia na pasta do jogo, onde fica o `.exe`.
2. Abra o jogo uma vez e feche.
3. Baixe este repositório (**Code > Download ZIP**) e copie a pasta `RostosAmigos` para `BepInEx/plugins/`.
4. Coloque dentro dela a pasta de cada rosto. O repositório não traz nenhum: [faça o seu](#fazer-um-rosto).

```
BepInEx/plugins/RostosAmigos/
├── RostosAmigos.dll
├── rostos.txt          quem usa qual rosto
└── Exemplo/            o nome da pasta vira o nome do botão
    ├── malha.bin       cabeça, dentes e óculos
    ├── pele.png        textura do rosto
    ├── tom.txt         pele do corpo: 0 clara, 1 média, 2 morena (opcional)
    ├── olho.txt        cor da íris, ex.: 0.27 0.145 0.07 (opcional)
    └── oculos.png      textura da armação (opcional)
```

No `rostos.txt`:

```
eu = Exemplo
Nome do amigo na Steam = OutroRosto
```

Cada jogador que quiser **ver** os rostos precisa do mod, das mesmas pastas e das linhas com os nomes.

Para desinstalar, apague `BepInEx/plugins/RostosAmigos`.

## Fazer um rosto

| Etapa | O que você faz | Guia |
|---|---|---|
| 1 | Instalar os programas e extrair a cabeça da sua cópia do jogo | [Preparar](docs/1-preparar.md) |
| 2 | Transformar fotos numa ficha com frente, 3/4 e perfil | [Ficha de referência](docs/2-ficha.md) |
| 3 | Esculpir o rosto sobre a cabeça do jogo | [Modelar](docs/3-modelar.md) |
| 4 | Pintar a pele a partir da ficha e fazer o óculos | [Pele e óculos](docs/4-pele-e-oculos.md) |
| 5 | Exportar, testar no jogo e enviar aos amigos | [Exportar e testar](docs/5-exportar-e-testar.md) |

Deu errado? Veja [Problemas comuns](docs/problemas.md). Quer mexer no código? Veja [Como funciona](docs/como-funciona.md).

![Rosto fictício de exemplo dentro do jogo](docs/img/exemplo_no_jogo.png)

*Rosto fictício, feito com estas ferramentas só para testar o processo. Para ficar parecido com uma pessoa, o trabalho está nas etapas 3 e 4.*

## Regras de bom uso

- **Peça autorização** antes de usar o rosto de alguém, de enviar as fotos a uma IA e de repassar o arquivo pronto.
- **Não publique** as pastas `trabalho/`, `rostos/` e `RostosAmigos/<Nome>/`. A primeira tem arquivos do jogo; as outras, rostos de pessoas. O `.gitignore` já bloqueia as três.
- Não use para se passar por alguém nem para constranger.

## Limitações

- Testado com o jogo em Unity 6000.5.4f1 e BepInEx 5.4.23.6. Uma atualização do jogo pode quebrar o mod.
- Testado no menu principal. Partida online e chapéus ainda não foram testados.
- O cabelo é o do próprio jogo, escolhido no guarda-roupa.

## Licença

O código e os guias estão sob a [licença MIT](LICENSE). O jogo, seus modelos e texturas pertencem aos seus donos e não estão incluídos. Projeto de fãs, sem ligação com os criadores do jogo.
