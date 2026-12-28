"""Passo 2 - cria o arquivo do Blender para modelar o rosto.

    blender -b --python ferramentas/2_montar_base.py -- --nome Exemplo
    blender -b --python ferramentas/2_montar_base.py -- --nome Exemplo --ficha rostos/Exemplo/ficha.png --angulo 40

Sai rostos/<Nome>/<Nome>.blend (com 3 cameras e a shape key do rosto) e rostos/<Nome>/boneco_do_jogo.png,
a imagem que ajuda a IA a acertar o enquadramento da ficha.
"""
import json
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix

sys.path.insert(0, str(Path(__file__).parent))
from comum_blender import *

ap = argumentos(__doc__)
ap.add_argument("--nome", required=True, help="nome do rosto: vira a pasta, a shape key e o botao no jogo")
ap.add_argument("--ficha", type=Path, help="imagem com 3 paineis lado a lado: frente, 3/4 e perfil")
ap.add_argument("--angulo", type=float, default=40, help="angulo do painel do meio")
ap.add_argument("--trabalho", type=Path, default=Path("trabalho"))
ap.add_argument("--saida", type=Path, default=Path("rostos"))
ap.add_argument("--refazer", action="store_true", help="apaga o .blend que ja existe e comeca de novo")
a = ap.parse_args()
pasta = (a.saida / a.nome).resolve()
pasta.mkdir(parents=True, exist_ok=True)
blend = pasta / (a.nome + ".blend")
texturas = (a.trabalho / "texturas").resolve()
info = json.loads((a.trabalho / "malhas" / "info.json").read_text(encoding="utf-8"))


def material(nome, textura=None, normal=None, brilho=0.5, alfa=None):
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    nos, liga = m.node_tree.nodes, m.node_tree.links.new
    b = next(n for n in nos if n.type == "BSDF_PRINCIPLED")
    b.inputs["Roughness"].default_value = brilho
    if textura:
        t = nos.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(str(texturas / (textura + ".png")), check_existing=True)
        liga(t.outputs["Color"], b.inputs["Base Color"])
        if alfa == "textura":
            liga(t.outputs["Alpha"], b.inputs["Alpha"])
    if isinstance(alfa, float):
        b.inputs["Alpha"].default_value = alfa
    return m


def criar(nome, mats, com_ajustes):
    """Monta a malha juntando os vertices que o Unity duplica nas emendas; guarda o caminho de volta."""
    d = np.load(a.trabalho / "malhas" / (nome + ".npz"))
    v = d["v"].astype(float) * ESPELHO
    tris, sub = d["tris"][:, ::-1], d["submalha"]
    parte = np.full(len(v), -1)
    parte[tris.ravel()] = np.repeat(sub, 3)
    desloc = d["ajustes"].astype(float) * ESPELHO if "ajustes" in d else np.zeros((0, len(v), 3))
    chave = np.c_[parte, v.round(5), desloc.transpose(1, 0, 2).reshape(len(v), -1).round(4)]
    _, prim, inv = np.unique(chave, axis=0, return_index=True, return_inverse=True)
    ordem = np.argsort(prim)
    pos = np.empty_like(ordem)
    pos[ordem] = np.arange(len(ordem))
    prim, mapa = prim[ordem], pos[inv.ravel()]
    faces = mapa[tris]
    ok = (faces[:, 0] != faces[:, 1]) & (faces[:, 1] != faces[:, 2]) & (faces[:, 0] != faces[:, 2])

    me = bpy.data.meshes.new(nome)
    me.from_pydata(v[prim].tolist(), [], faces[ok].tolist())
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", d["uv"][tris[ok]].ravel().astype("f4"))
    me.polygons.foreach_set("material_index", sub[ok].astype("i4"))
    me.shade_smooth()
    for m in mats:
        me.materials.append(m)
    o = bpy.data.objects.new(nome, me)
    bpy.context.scene.collection.objects.link(o)
    at = me.attributes.new("indice_unity", "INT", "POINT")  # so para conferencia
    at.data.foreach_set("value", prim.astype("i4"))
    np.save(a.trabalho / "malhas" / (nome + "_mapa.npy"), mapa)
    if com_ajustes:
        o.shape_key_add(name="Basis")
        for k, n in enumerate(info[nome]["ajustes"]):  # controles do proprio jogo: bons para comecar
            kb = o.shape_key_add(name=n.split(".")[-1], from_mix=False)
            kb.data.foreach_set("co", (v + desloc[k])[prim].ravel().astype("f4"))
            kb.slider_min, kb.slider_max, kb.value = -1, 1, 0
        kb = o.shape_key_add(name=a.nome, from_mix=False)
        kb.value = 1
        o.active_shape_key_index = len(o.data.shape_keys.key_blocks) - 1
    if nome == CABECA:  # protege olhos e cilios na escultura; so a pele fica livre
        me.attributes.new(".sculpt_mask", "FLOAT", "POINT").data.foreach_set("value", (parte[prim] > 0).astype("f4"))
    erro = np.abs(v[prim][mapa] - v).max()
    assert erro < 2e-5, "a malha nao volta igual"
    print("%s: %d vertices no Unity, %d no Blender" % (nome, len(v), len(prim)))
    return o


def cameras():
    saida = []
    for nome, graus, cy in zip(("Frente", "TresQuartos", "Perfil"), (0, a.angulo, 90), CENTRO_Y):
        dir_, para = eixos(graus)
        dados = bpy.data.cameras.new(nome)
        dados.type, dados.ortho_scale, dados.sensor_fit = "ORTHO", ALTURA_M, "VERTICAL"
        c = bpy.data.objects.new("Camera_" + nome, dados)
        bpy.context.scene.collection.objects.link(c)
        m = Matrix.Identity(4)
        for i in range(3):
            m[i][0], m[i][1], m[i][2] = dir_[i], (0, 0, 1)[i], para[i]
            m[i][3] = (0, cy, CENTRO_Z)[i] + para[i] * 2
        c.matrix_world = m
        saida.append(c)
    return saida


def por_ficha(cams):
    im = ler_imagem(a.ficha)
    h, w = im.shape[:2]
    if abs(w / h / 3 - PROPORCAO) > 0.02:
        raise SystemExit("A ficha precisa ser 16:9 com 3 paineis iguais (esta e %dx%d)" % (w, h))
    for k, c in enumerate(cams):
        p = pasta / ("ficha_%s.png" % c.name.split("_")[1])
        salvar_imagem(p, im[:, w * k // 3: w * (k + 1) // 3])
        c.data.show_background_images = True
        f = c.data.background_images.new()
        f.image = bpy.data.images.load(str(p))
        f.alpha, f.display_depth, f.frame_method = 0.5, "FRONT", "FIT"


def fotografar(cams, caminho):
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 448, 756, 100
    partes = []
    for c in cams:
        sc.camera, tmp = c, pasta / "_tmp.png"
        sc.render.filepath = str(tmp)
        bpy.ops.render.render(write_still=True)
        partes.append(ler_imagem(tmp))
        tmp.unlink()
    salvar_imagem(caminho, np.concatenate(partes, 1)[..., :3])
    sc.camera = cams[0]


if blend.exists() and not a.refazer:
    if not a.ficha:
        raise SystemExit("%s ja existe. Use --ficha para por a ficha nele ou --refazer para apagar e recomecar." % blend)
    bpy.ops.wm.open_mainfile(filepath=str(blend))  # so troca as cameras: o que voce modelou fica
    for c in [o for o in bpy.data.objects if o.type == "CAMERA"]:
        bpy.data.objects.remove(c)
    cams = cameras()
    por_ficha(cams)
    bpy.context.scene.camera = cams[0]
    bpy.ops.wm.save_mainfile()
    print("Ficha colocada em", blend)
else:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    invisivel = {n: material(n, alfa=0.0) for n in ("M_Eye_Water", "M_Eye_AO_Simple")}
    pele = material("M_CC_Head", "T_Skin_Head_01")
    criar(CABECA, [pele, material("M_Eyes", "T_Eye_Iris2", brilho=0.15), material("M_Eyelashes", "CC_Eyelashes", alfa="textura"),
                   invisivel["M_Eye_Water"], invisivel["M_Eye_AO_Simple"]], True)
    criar(DENTES, [material("M_Teeth", "T_Teeth_Texturing_Color", brilho=0.3)], True)
    corpo = criar("CC_Body_Male_LOD0", [material("M_CC_Body", "T_Skin_Body_01")], False)
    corpo.hide_select = True
    cams = cameras()
    mundo = bpy.data.worlds.new("Luz")
    bpy.context.scene.world = mundo
    mundo.use_nodes = True
    fundo = next(n for n in mundo.node_tree.nodes if n.type == "BACKGROUND")
    fundo.inputs["Color"].default_value, fundo.inputs["Strength"].default_value = (0.5, 0.5, 0.5, 1), 1.0
    sol = bpy.data.objects.new("Sol", bpy.data.lights.new("Sol", "SUN"))
    sol.data.energy, sol.rotation_euler = 1.5, (0.9, 0, 0.5)
    bpy.context.scene.collection.objects.link(sol)
    bpy.context.scene.view_settings.view_transform = "Standard"
    fotografar(cams, pasta / "boneco_do_jogo.png")
    if a.ficha:
        por_ficha(cams)
    cab = bpy.data.objects[CABECA]
    bpy.context.view_layer.objects.active = cab
    cab.select_set(True)
    if blend.exists():
        blend.unlink()
    bpy.ops.wm.save_as_mainfile(filepath=str(blend))
    print("Criado", blend)
