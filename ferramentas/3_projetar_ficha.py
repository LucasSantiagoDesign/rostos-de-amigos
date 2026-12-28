"""Passo 3 - pinta a textura do rosto projetando os 3 paineis da ficha na malha ja modelada.

    blender -b rostos/Exemplo/Exemplo.blend --python ferramentas/3_projetar_ficha.py -- --nome Exemplo --ficha rostos/Exemplo/ficha.png --angulo 40

Sai rostos/<Nome>/pele_ficha.png. E um ponto de partida: retoque no Texture Paint do Blender ou no Photoshop/GIMP.
O lado que a ficha nao mostra e espelhado.
"""
import sys
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from comum_blender import *
from imagem import borrar, suave

ap = argumentos(__doc__)
ap.add_argument("--nome", required=True)
ap.add_argument("--ficha", required=True, type=Path)
ap.add_argument("--angulo", type=float, default=40)
ap.add_argument("--trabalho", type=Path, default=Path("trabalho"))
ap.add_argument("--saida", type=Path, default=Path("rostos"))
ap.add_argument("--tamanho", type=int, default=2048)
a = ap.parse_args()

obj = bpy.data.objects[CABECA]
V = coordenadas(obj, a.nome)
me = obj.data
F = np.array([p.vertices[:] for p in me.polygons])
mat = np.array([p.material_index for p in me.polygons])
uv = np.empty(len(me.loops) * 2, "f4")
me.uv_layers[0].data.foreach_get("uv", uv)
uv = uv.reshape(-1, 3, 2)
normal = np.zeros_like(V)
c = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
pele = mat == 0
for i in range(3):
    np.add.at(normal, F[pele, i], c[pele])
normal /= np.linalg.norm(normal, axis=1)[:, None] + 1e-12


def desenhar(p, faces, larg, alt, prof=None):
    """Rasteriza triangulos 2D: devolve, por pixel, a face, os pesos dos 3 cantos e a profundidade."""
    face = np.full((alt, larg), -1)
    peso, z = np.zeros((alt, larg, 3)), np.full((alt, larg), -1e9)
    for f, (q, k) in enumerate(zip(p, faces)):
        A, B, C = q
        D = (B[1] - C[1]) * (A[0] - C[0]) + (C[0] - B[0]) * (A[1] - C[1])
        x0, y0 = np.maximum(np.ceil(q.min(0)), 0).astype(int)
        x1, y1 = np.minimum(np.floor(q.max(0)), (larg - 1, alt - 1)).astype(int)
        if abs(D) < 1e-12 or x1 < x0 or y1 < y0:
            continue
        X, Y = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
        u = ((B[1] - C[1]) * (X - C[0]) + (C[0] - B[0]) * (Y - C[1])) / D
        v = ((C[1] - A[1]) * (X - C[0]) + (A[0] - C[0]) * (Y - C[1])) / D
        w = np.stack([u, v, 1 - u - v], -1)
        zz = w @ prof[k] if prof is not None else np.zeros(X.shape)
        ok = (w >= -1e-6).all(-1) & (zz > z[y0:y1 + 1, x0:x1 + 1])
        face[y0:y1 + 1, x0:x1 + 1][ok] = f
        peso[y0:y1 + 1, x0:x1 + 1][ok] = w[ok]
        z[y0:y1 + 1, x0:x1 + 1][ok] = zz[ok]
    return face, peso, z


T = a.tamanho
Fp, uvp = F[pele], uv[pele]
face, peso, _ = desenhar(np.stack([uvp[..., 0] * T - 0.5, (1 - uvp[..., 1]) * T - 0.5], -1), Fp, T, T)
dentro = face >= 0
P = (V[Fp[face[dentro]]] * peso[dentro][..., None]).sum(1)
N = (normal[Fp[face[dentro]]] * peso[dentro][..., None]).sum(1)
N /= np.linalg.norm(N, axis=1)[:, None] + 1e-12

ficha = ler_imagem(a.ficha)[..., :3]
H, W = ficha.shape[:2]
lin = lambda s: np.where(s <= 0.04045, s / 12.92, ((s + 0.055) / 1.055) ** 2.4)
srgb = lambda s: np.where(s <= 0.0031308, s * 12.92, 1.055 * np.clip(s, 0, None) ** (1 / 2.4) - 0.055)
ficha = lin(ficha)


def amostra(im, x, y):
    h, w = im.shape[:2]
    x, y = np.clip(x, 0, w - 1.001), np.clip(y, 0, h - 1.001)
    i, j = x.astype(int), y.astype(int)
    fx, fy = (x - i)[:, None], (y - j)[:, None]
    return (im[j, i] * (1 - fx) + im[j, i + 1] * fx) * (1 - fy) + (im[j + 1, i] * (1 - fx) + im[j + 1, i + 1] * fx) * fy


soma, total = np.zeros((len(P), 3)), np.zeros(len(P))
for k, graus in enumerate((0, a.angulo, 90)):
    dir_, para = eixos(graus)
    centro = np.array([0, CENTRO_Y[k], CENTRO_Z])
    painel = ficha[:, W * k // 3: W * (k + 1) // 3]
    esc = H / ALTURA_M

    def tela(Q):
        q = Q - centro
        return np.stack([painel.shape[1] / 2 + q @ dir_ * esc - 0.5, H / 2 - q[:, 2] * esc - 0.5], -1)

    r = 756 / H  # o mapa de profundidade pode ser menor que a ficha
    prof = desenhar(tela(V)[F] * r, F, int(painel.shape[1] * r), 756, (V - centro) @ para)[2]
    for lado in ((1,) if k == 0 else (1, -1)):  # -1 = espelha o lado escondido
        Q, Nq = P * [lado, 1, 1], N * [lado, 1, 1]
        t = tela(Q)
        ix = np.clip((t * r).round().astype(int), 0, (prof.shape[1] - 1, 755))
        visivel = (Q - centro) @ para > prof[ix[:, 1], ix[:, 0]] - 0.004
        w = np.clip(Nq @ para - 0.2, 0, 1) ** 3 * visivel
        if k:  # no meio do rosto manda a vista de frente, que tem os dois lados de verdade
            w *= suave(np.abs(P[:, 0]), 0.02, 0.05) if k == 1 else suave(np.abs(P[:, 0]), 0.045, 0.065)
        soma += amostra(painel, t[:, 0], t[:, 1]) * w[:, None]
        total += w

base = lin(ler_imagem(a.trabalho / "texturas" / "T_Skin_Head_01.png")[..., :3])
if base.shape[0] != T:
    base = base[(np.arange(T) * base.shape[0] // T)][:, (np.arange(T) * base.shape[1] // T)]
cor, conf = np.zeros((T, T, 3)), np.zeros((T, T))
cor[dentro], conf[dentro] = soma / (total[:, None] + 1e-9), suave(total, 0.01, 0.08)
bom = conf > 0.9
razao = np.median(cor[bom], 0) / np.median(base[bom], 0)  # o que a ficha nao cobre usa a pele do jogo no mesmo tom
num, den = borrar(cor * conf[..., None], 4), borrar(conf, 4)[..., None]
borda = np.where(den > 0.02, num / (den + 1e-9), base * razao)
preenche = np.where(dentro[..., None], base * razao, borda)
saida = cor * conf[..., None] + preenche * (1 - conf[..., None])
destino = a.saida / a.nome / "pele_ficha.png"
salvar_imagem(destino, srgb(np.clip(saida, 0, 1)))
print("Coberto pela ficha: %.0f%% da pele. Salvo em %s" % (bom.sum() / dentro.sum() * 100, destino))
