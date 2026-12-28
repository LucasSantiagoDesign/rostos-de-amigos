"""Passo 4 - transforma o rosto modelado no malha.bin que o mod le.

    blender -b rostos/Exemplo/Exemplo.blend --python ferramentas/4_exportar.py -- --nome Exemplo

Escreve RostosAmigos/<Nome>/malha.bin. Se houver um objeto chamado Oculos_<Nome>, ele vai junto.
O formato do arquivo esta em docs/como-funciona.md.
"""
import json
import struct
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).parent))
from comum_blender import *

ap = argumentos(__doc__)
ap.add_argument("--nome", required=True)
ap.add_argument("--trabalho", type=Path, default=Path("trabalho"))
ap.add_argument("--mod", type=Path, default=Path("RostosAmigos"))
ap.add_argument("--olho-lod2", type=float, default=1.2, help="mm que o olho recua na malha de longe (LOD2)")
ap.add_argument("--olho-lod3", type=float, default=1.6, help="mm que o olho recua na malha mais distante (LOD3)")
a = ap.parse_args()
malhas = a.trabalho / "malhas"
info = json.loads((malhas / "info.json").read_text(encoding="utf-8"))
NOMES = ["CC_Head_Male_LOD%d" % i for i in range(4)] + [DENTES]


def carregar(n):
    return dict(np.load(malhas / (n + ".npz")))


def antes_e_depois(n):
    """Posicoes neutras e do rosto, de volta na ordem de vertices do Unity."""
    o = bpy.data.objects[n]
    mapa = np.load(malhas / (n + "_mapa.npy"))
    blocos = o.data.shape_keys.key_blocks
    if len(o.data.vertices) != mapa.max() + 1:
        raise SystemExit("%s mudou de quantidade de vertices. Nao crie nem apague vertices: so mova." % n)
    base = coordenadas(o, blocos[0].name)
    if a.nome not in blocos and n == DENTES:
        return base[mapa], base[mapa]
    return base[mapa], coordenadas(o, a.nome)[mapa]


def subs(d):
    return [d["tris"][d["submalha"] == i] for i in range(d["submalha"].max() + 1)]


def normais(V, F, igual):
    c = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    n = np.zeros((igual.max() + 1, 3))
    for i in range(3):
        np.add.at(n, igual[F[:, i]], c)
    n = n[igual]
    return n / (np.linalg.norm(n, axis=1)[:, None] + 1e-12)


# superficie de referencia por material: e dela que as malhas de longe (LOD1-3) copiam a deformacao
origem = {}
for n in (CABECA, DENTES):
    antes, depois = antes_e_depois(n)
    d = carregar(n)
    if np.abs(antes * ESPELHO - d["v"]).max() > 1e-5:
        raise SystemExit(n + ": a forma neutra (Basis) foi alterada. Modele so na shape key do rosto.")
    for m, F in zip(info[n]["materiais"], subs(d)):
        origem[m] = antes, depois - antes, F, BVHTree.FromPolygons([Vector(v) for v in antes], [tuple(map(int, f)) for f in F])


def copiar_deformacao(P, material):
    antes, desloc, F, arvore = origem[material]
    saida = np.zeros_like(P)
    for i, p in enumerate(P):
        c, _n, f, _d = arvore.find_nearest(Vector(p))
        w = np.linalg.lstsq(np.vstack([antes[F[f]].T, np.ones(3)]), np.r_[np.array(c), 1], rcond=None)[0].clip(0, 1)
        saida[i] = w / w.sum() @ desloc[F[f]]
    return saida


def texto(s):
    b = s.encode()
    return struct.pack("<i", len(b)) + b


def gravar(arq, nome, v, n, t, uv, ossos, pesos, bind, tris, ajustes):
    for q in (v, n, t, uv, pesos):
        assert np.isfinite(q).all(), nome + ": numero invalido"
    pesos = pesos / pesos.sum(1)[:, None]
    assert ossos.max() < len(bind), nome + ": osso inexistente"
    arq.write(texto(nome) + struct.pack("<iii", len(v), len(tris), len(bind)))
    for q, tipo in ((v, "<f4"), (n, "<f4"), (t, "<f4"), (uv, "<f4"), (ossos, "<i4"), (pesos, "<f4"), (bind, "<f4")):
        arq.write(q.astype(tipo).tobytes())
    for q in tris:
        arq.write(struct.pack("<i", q.size) + q.astype("<i4").tobytes())
    arq.write(struct.pack("<i", len(ajustes)) + b"".join(texto(x) for x in ajustes))


def oculos():
    o = bpy.data.objects.get("Oculos_" + a.nome)
    if o is None:
        return []
    if len(o.data.materials) != 2 or not o.data.uv_layers:
        raise SystemExit(o.name + " precisa de 2 materiais (1o lente, 2o armacao) e de um mapa UV")
    lista = []
    for l, razao in enumerate((1.0, 0.5, 0.2, 0.09)):
        md = o.modifiers.new("reduzir", "DECIMATE")
        md.ratio, md.use_collapse_triangulate = razao, True
        bpy.context.view_layer.update()
        av = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
        me = av.to_mesh()
        me.transform(o.matrix_world)
        me.calc_loop_triangles()
        T = np.array([t.loops[:] for t in me.loop_triangles])
        mat = np.array([t.material_index for t in me.loop_triangles])
        vi = np.array([q.vertex_index for q in me.loops])
        U = np.array([q.uv[:] for q in me.uv_layers[0].data])
        N = np.array([q.vector[:] for q in me.corner_normals])
        P = np.array([v.co[:] for v in me.vertices])[vi]
        _, ix, inv = np.unique(np.c_[vi, (U * 1e4).round(), (N * 100).round()].astype(int), axis=0, return_index=True, return_inverse=True)
        T, P, U, N = inv.ravel()[T], P[ix], U[ix], N[ix]
        tg = np.cross(N, [0, 0, 1.0])
        tg /= np.linalg.norm(tg, axis=1)[:, None] + 1e-9
        g = carregar("Oculos_LOD%d" % l)
        osso = info["Oculos_LOD%d" % l]["ossos"].index("head")
        lista.append(("Glasses_LOD%d" % l, P * ESPELHO, N * ESPELHO, np.c_[tg * ESPELHO, np.ones(len(P))], U,
                      np.tile([osso, 0, 0, 0], (len(P), 1)), np.tile([1.0, 0, 0, 0], (len(P), 1)), g["bind"],
                      [T[mat == s][:, ::-1] for s in (0, 1)], []))
        av.to_mesh_clear()
        o.modifiers.remove(md)
    return lista


extras = oculos()
destino = a.mod / a.nome
destino.mkdir(parents=True, exist_ok=True)
with open(destino / "malha.bin", "wb") as arq:
    arq.write(b"ROSTO1\0\0" + struct.pack("<i", len(NOMES) + len(extras)))
    for nome in NOMES:
        d = carregar(nome)
        P, tris, mats = d["v"] * ESPELHO, subs(d), info[nome]["materiais"]
        if nome in (CABECA, DENTES):
            antes, depois = antes_e_depois(nome)
            desloc = depois - antes
        else:
            desloc = np.zeros_like(P)
            for m, F in zip(mats, tris):
                i = np.unique(F)
                desloc[i] = copiar_deformacao(P[i], m)
                recuo = {"2": a.olho_lod2, "3": a.olho_lod3}.get(nome[-1], 0) / 1000
                if m.startswith("M_Eye") and m != "M_Eyelashes":  # senao o olho fura a palpebra simplificada
                    desloc[i, 1] += recuo
        V = P + desloc
        F = d["tris"][:, ::-1]
        _, igual = np.unique(P.round(5), axis=0, return_inverse=True)
        n0, n1 = normais(P, F, igual.ravel()), normais(V, F, igual.ravel())
        original = d["n"] * ESPELHO
        n = original + np.sign((n0 * original).sum(1).mean()) * (n1 - n0)
        n /= np.linalg.norm(n, axis=1)[:, None]
        t = d["t"][:, :3] * ESPELHO
        t = t - n * (t * n).sum(1)[:, None]
        t /= np.linalg.norm(t, axis=1)[:, None] + 1e-12
        gravar(arq, nome, V * ESPELHO, n * ESPELHO, np.c_[t * ESPELHO, d["t"][:, 3]], d["uv"], d["ossos"], d["pesos"], d["bind"], tris, info[nome]["ajustes"])
        print("%s: moveu ate %.1f mm" % (nome, np.linalg.norm(desloc, axis=1).max() * 1000))
    for x in extras:
        gravar(arq, *x)
        print("%s: %d vertices" % (x[0], len(x[1])))
print("Salvo", destino / "malha.bin")
