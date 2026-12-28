"""Passo 5 - deixa a textura com o mesmo tom da pele do jogo, para o pescoco nao ter emenda.

    python ferramentas/5_ajustar_pele.py --nome Exemplo --pele rostos/Exemplo/pele_ficha.png

Tira a luz da foto (tom geral) e mantem os detalhes: barba, sinais, sobrancelha.
Escreve RostosAmigos/<Nome>/pele.png e tom.txt.
"""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image

from imagem import ampliar, borrar, suave

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--nome", required=True)
ap.add_argument("--pele", required=True, type=Path)
ap.add_argument("--tom", type=int, default=1, choices=(0, 1, 2), help="pele do corpo no jogo: 0 clara, 1 media, 2 morena")
ap.add_argument("--so-rosto", action="store_true", help="usa orelha e couro cabeludo do jogo, aproveita so o rosto")
ap.add_argument("--forca", type=float, default=0.85, help="0 = deixa o tom da ficha, 1 = tom igual ao do jogo")
ap.add_argument("--trabalho", type=Path, default=Path("trabalho"))
ap.add_argument("--mod", type=Path, default=Path("RostosAmigos"))
a = ap.parse_args()

T, K = 2048, 4
linear = lambda c: np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
srgb = lambda c: np.where(c <= 0.0031308, c * 12.92, 1.055 * np.clip(c, 0, None) ** (1 / 2.4) - 0.055)
abrir = lambda p: linear(np.asarray(Image.open(p).convert("RGB").resize((T, T), Image.LANCZOS), float) / 255)
reduzir = lambda m: m.reshape(T // K, K, T // K, K, 3).mean((1, 3))
LUZ = np.array([0.3, 0.59, 0.11])

rosto, jogo = abrir(a.pele), abrir(a.trabalho / "texturas" / "T_Skin_Head_01.png")
r4, j4 = reduzir(rosto), reduzir(jogo)
luz, luz_jogo = r4 @ LUZ, j4 @ LUZ

# so conta pele limpa: barba, sobrancelha, labio e sombra ficam fora da media
peso = np.ones(luz.shape)
for _ in range(3):
    media = borrar(luz * peso, 12) / (borrar(peso, 12) + 1e-6)
    peso = ((luz > 0.8 * media) & (luz < 1.6 * media) & (r4[..., 0] > r4[..., 2] * 1.12) & (luz_jogo > 0.12)).astype(float)


def tom_geral(m):
    soma, total = 0, 0
    for raio, forca in ((13, 1.0), (40, 0.03)):
        soma = soma + forca * borrar(m * peso[..., None], raio)
        total = total + forca * borrar(peso, raio)[..., None]
    return soma / (total + 1e-9)


y = ((np.arange(T // K) + 0.5) / (T // K))[:, None, None]
forca = a.forca + (1 - a.forca) * np.clip((y - 0.70) / 0.10, 0, 1)  # no pescoco iguala por completo
ganho = np.clip(tom_geral(j4) / (tom_geral(r4) + 1e-6), 0.4, 2.2) ** forca
saida = rosto * ampliar(ganho, T, T)

Y, X = (np.mgrid[0:T, 0:T] + 0.5) / T
if a.so_rosto:
    troca = suave(np.sqrt(((X - 0.5) / 0.36) ** 2 + ((Y - 0.45) / 0.365) ** 2), 0.97, 1.10)
else:  # do queixo para baixo e a pele do jogo
    linha = np.interp(np.abs(X - 0.5), [0, 0.09, 0.20, 0.27, 0.36, 0.41, 0.5], [0.785, 0.77, 0.725, 0.69, 0.63, 0.53, 0.485])
    troca = suave(Y - linha, 0, 0.045)
saida = saida * (1 - troca[..., None]) + jogo * troca[..., None]

destino = a.mod / a.nome
destino.mkdir(parents=True, exist_ok=True)
Image.fromarray((np.clip(srgb(saida), 0, 1) * 255).round().astype("uint8")).save(destino / "pele.png")
(destino / "tom.txt").write_text(str(a.tom))
print("Salvo", destino / "pele.png")
