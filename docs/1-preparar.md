# 1. Preparar

## Programas

| Programa | Para quê |
|---|---|
| PC Store Simulator Together | A cabeça original sai da sua cópia |
| [Python 3.10+](https://www.python.org/downloads/) | Rodar as ferramentas |
| [Blender](https://www.blender.org/download/) | Modelar. Testado no 5.3 |
| [BepInEx 5 x64](https://github.com/BepInEx/BepInEx/releases) | Carregar o mod no jogo |

Um editor de imagens (GIMP, Krita, Photoshop) ajuda no retoque da pele, mas não é obrigatório.

## Baixar o repositório

Baixe por **Code > Download ZIP** e extraia. Abra o PowerShell nessa pasta: todos os comandos dos guias são rodados nela.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Se o PowerShell recusar o `Activate.ps1`, rode antes `Set-ExecutionPolicy -Scope Process Bypass`. Vale só para essa janela.

Deixe o caminho do Blender e o do jogo guardados em variáveis. Ajuste para o seu computador:

```powershell
$blender = "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
$jogo = "C:\Program Files (x86)\Steam\steamapps\common\PC Store Simulator Together"
```

## Extrair a cabeça

```powershell
python ferramentas/1_extrair.py --jogo $jogo
```

Leva alguns segundos e cria a pasta `trabalho/`, com a cabeça masculina em 4 níveis de detalhe, os dentes, o óculos e as texturas. Não altera nada no jogo.

## Criar o arquivo do Blender

Troque `Exemplo` pelo nome do rosto. Use só letras e números: ele vira o nome da pasta e do botão no jogo.

```powershell
& $blender -b --python ferramentas/2_montar_base.py -- --nome Exemplo
```

Saem dois arquivos em `rostos/Exemplo/`:

- `Exemplo.blend`, onde você vai modelar;
- `boneco_do_jogo.png`, a cabeça do jogo em 3 vistas, usada na próxima etapa.

Próximo: [Ficha de referência](2-ficha.md)
