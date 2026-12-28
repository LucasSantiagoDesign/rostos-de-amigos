# Problemas comuns

Quase todo erro do mod aparece em `BepInEx/LogOutput.log`. Procure por `Rostos de Amigos`.

| O que acontece | O que fazer |
|---|---|
| Não existe `LogOutput.log` | O BepInEx não carregou. O `winhttp.dll` precisa estar ao lado do `.exe` do jogo, e a versão deve ser a **5**, x64 |
| O botão do rosto não aparece | Falta `malha.bin` na pasta do rosto |
| O botão aparece, mas o rosto não muda | Falta `pele.png`, ou ela é inválida. O motivo está no log |
| Os botões estão apagados | O personagem está no corpo feminino. Os rostos só servem no masculino |
| Nenhum botão, mas o F8 funciona | O jogo mudou a tela do guarda-roupa. O log mostra "Sem botoes no guarda-roupa" |
| Meu amigo não vê o rosto | Ele precisa do mod, da pasta do rosto e da linha com o seu nome no `rostos.txt` dele |
| O jogo fecha sozinho depois de uns segundos | Apague o `teste.txt` da pasta do mod |
| A armação do óculos ficou branca | Falta `oculos.png` |
| "mudou de quantidade de vertices" | Algum vértice foi criado ou apagado. Volte a uma cópia anterior do `.blend` |
| "a forma neutra (Basis) foi alterada" | A escultura foi feita na `Basis`, e não na shape key do rosto |
| "nao tem a shape key" | O nome da shape key é diferente do `--nome` |
| Rosto pintado fora do lugar | Malha e ficha não encaixam, ou o `--angulo` está errado |
| Pescoço com outra cor | Teste outro `--tom`, ou `--forca 1` no `5_ajustar_pele.py` |
| Mancha estranha na orelha ou na nuca | Retoque a pele ou use `--so-rosto` |
| "O jogo mudou: nao achei..." | Uma atualização mudou os nomes internos. As ferramentas precisam ser adaptadas |
| `pip` ou `python` não encontrado | Reinstale o Python marcando **Add python.exe to PATH** |

Para desligar todos os mods sem apagar nada, abra `doorstop_config.ini` na pasta do jogo e troque `enabled = true` por `enabled = false`.
