"""Passo 1 - tira da SUA copia do jogo a cabeca masculina, os dentes, o oculos e as texturas de pele.

    python ferramentas/1_extrair.py --jogo "C:/.../PC Store Simulator Together"

Cria a pasta trabalho/ (nunca publique essa pasta: ela contem arquivos do jogo).
"""
import argparse
import json
import re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import UnityPy
from UnityPy.helpers.MeshHelper import MeshHandler

from leitor_unity import PacoteUnity

MALHAS = re.compile(r"CC_Head_Male_LOD[0-3]|CC_Teeth_Male_LOD0|CC_Body_Male_LOD0")
TEXTURAS = re.compile(r"T_Skin_(Head|Body)_0[12]|T_CC_Head_N|T_Eye_Iris2|T_Teeth_Texturing_Color|CC_Eyelashes")

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--jogo", required=True, type=Path, help="pasta onde fica o .exe do jogo")
ap.add_argument("--trabalho", default=Path("trabalho"), type=Path)
a = ap.parse_args()

dados = next(iter(a.jogo.glob("*_Data/data.unity3d")), None)
if dados is None:
    raise SystemExit("Nao achei *_Data/data.unity3d em " + str(a.jogo))
for p in ("malhas", "texturas"):
    (a.trabalho / p).mkdir(parents=True, exist_ok=True)

pacote = PacoteUnity(dados)
print("Unity", pacote.versao_unity, "- lendo resources.assets...")
UnityPy.config.FALLBACK_UNITY_VERSION = pacote.versao_unity
objetos = {o.path_id: o for o in UnityPy.load(pacote.ler("resources.assets")).objects}


def nome(pid):
    return objetos[pid].peek_name() if pid in objetos else None


def dados_externos(sd):
    return pacote.ler(Path(sd.path).name, sd.offset, sd.size)


def matriz(x):
    x = [list(l) if hasattr(l, "__len__") else [l] for l in x]
    return np.array(x)


def ler_malha(m):
    sd = m.m_StreamData
    if sd and sd.size:
        m.m_VertexData.m_DataSize = dados_externos(sd)
        sd.path, sd.size = "", 0
    h = MeshHandler(m)
    h.process()
    n = h.m_VertexCount
    d = dict(v=matriz(h.m_Vertices)[:, :3], n=matriz(h.m_Normals)[:, :3], uv=matriz(h.m_UV0)[:, :2])
    d["t"] = matriz(h.m_Tangents) if h.m_Tangents else np.tile([1.0, 0, 0, 1], (n, 1))
    tris = [np.array(t).reshape(-1, 3) for t in h.get_triangles()]
    d["tris"] = np.concatenate(tris)
    d["submalha"] = np.concatenate([np.full(len(t), i) for i, t in enumerate(tris)])
    if h.m_BoneIndices and h.m_BoneIndices[0] is not None:
        bi = matriz(h.m_BoneIndices)
        bw = matriz(h.m_BoneWeights) if h.m_BoneWeights and h.m_BoneWeights[0] is not None else np.eye(1, bi.shape[1]).repeat(n, 0)
        falta = 4 - bi.shape[1]
        d["ossos"], d["pesos"] = np.pad(bi, ((0, 0), (0, falta))), np.pad(bw.astype(float), ((0, 0), (0, falta)))
    d["bind"] = np.array([[getattr(b, f"e{l}{c}") for l in range(4) for c in range(4)] for b in m.m_BindPose], "f4")
    s, nomes = m.m_Shapes, []
    if s and s.vertices:
        nomes = [c.name for c in s.channels]
        desloc = np.zeros((len(nomes), n, 3), "f4")
        for k, q in enumerate(s.shapes):
            for x in s.vertices[q.firstVertex: q.firstVertex + q.vertexCount]:
                desloc[k, x.index] = x.vertex.x, x.vertex.y, x.vertex.z
        d["ajustes"] = desloc
    return d, nomes, len(tris)


def caminho_na_cena(pid):
    partes = []
    while pid in objetos:
        t = objetos[pid].read()
        partes.append(nome(t.m_GameObject.path_id))
        pid = t.m_Father.path_id if t.m_Father else 0
    return "/".join(partes[::-1])


info = {}
for o in objetos.values():
    if o.type.name == "Mesh" and MALHAS.fullmatch(o.peek_name() or ""):
        d, ajustes, subs = ler_malha(o.read())
        np.savez_compressed(a.trabalho / "malhas" / (o.peek_name() + ".npz"), **d)
        info[o.peek_name()] = dict(vertices=len(d["v"]), submalhas=subs, ajustes=ajustes)
        print("malha", o.peek_name(), len(d["v"]), "vertices")

for o in objetos.values():
    if o.type.name != "SkinnedMeshRenderer":
        continue
    r = o.read()
    n = nome(r.m_Mesh.path_id) or ""
    if n in info:
        info[n].setdefault("materiais", [nome(m.path_id) or "?" for m in r.m_Materials])
    elif re.match(r"Glasses_LOD\d", n):  # o oculos masculino e o que esta dentro de Glasses_M
        go = objetos[r.m_GameObject.path_id].read()
        tr = next(c.component.path_id for c in go.m_Component if objetos[c.component.path_id].type.name == "Transform")
        chave = "Oculos_LOD" + n[11]
        if caminho_na_cena(tr).startswith("Glasses_M") and chave not in info:
            d, _aj, subs = ler_malha(objetos[r.m_Mesh.path_id].read())
            np.savez_compressed(a.trabalho / "malhas" / (chave + ".npz"), **d)
            info[chave] = dict(vertices=len(d["v"]), submalhas=subs, ossos=[caminho_na_cena(b.path_id).split("/")[-1] for b in r.m_Bones])
            print("oculos", chave, len(d["v"]), "vertices")
(a.trabalho / "malhas" / "info.json").write_text(json.dumps(info, indent=1), encoding="utf-8")


def salvar_textura(o):
    t = o.read()
    sd = t.m_StreamData
    if sd and sd.size:
        t.image_data = dados_externos(sd)
        sd.path, sd.size, sd.offset = "", 0, 0
    t.image.save(a.trabalho / "texturas" / (t.m_Name + ".png"), compress_level=1)
    return "textura %s %dx%d" % (t.m_Name, t.m_Width, t.m_Height)


lista = [o for o in objetos.values() if o.type.name == "Texture2D" and TEXTURAS.fullmatch(o.peek_name() or "")]
with ThreadPoolExecutor(4) as ex:
    for linha in ex.map(salvar_textura, lista):
        print(linha)

falta = [n for n in ["CC_Head_Male_LOD%d" % i for i in range(4)] + ["CC_Teeth_Male_LOD0"] if "materiais" not in info.get(n, {})]
if falta:
    raise SystemExit("O jogo mudou: nao achei " + ", ".join(falta))
print("Pronto. Proximo passo: 2_montar_base.py")
