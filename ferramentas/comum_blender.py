"""Funcoes usadas pelos scripts que rodam dentro do Blender."""
import argparse
import math
import sys
from pathlib import Path

import bpy
import numpy as np

# Enquadramento da ficha: 3 paineis (frente, 3/4, perfil), cada um com 0,50 m de altura.
ALTURA_M = 0.50
CENTRO_Z = 1.645
CENTRO_Y = (0.0, -0.01, -0.035)
PROPORCAO = 448 / 756  # largura / altura de um painel
CABECA, DENTES = "CC_Head_Male_LOD0", "CC_Teeth_Male_LOD0"
ESPELHO = np.array([-1.0, 1, 1])  # Unity e Blender tem o eixo X invertido


def argumentos(doc):
    ap = argparse.ArgumentParser(description=doc, formatter_class=argparse.RawDescriptionHelpFormatter)
    ler = ap.parse_args
    ap.parse_args = lambda: ler(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    return ap


def eixos(graus):
    """Direita da imagem e direcao da camera para uma vista girada em 'graus'."""
    t = math.radians(graus)
    return np.array([math.cos(t), math.sin(t), 0]), np.array([math.sin(t), -math.cos(t), 0])


def ler_imagem(caminho):
    """Imagem como matriz (altura, largura, 4), primeira linha em cima, valores 0-1."""
    i = bpy.data.images.load(str(Path(caminho).resolve()), check_existing=False)
    w, h = i.size
    if not w:
        raise SystemExit("Nao consegui abrir " + str(caminho))
    a = np.empty(w * h * 4, "f4")
    i.pixels.foreach_get(a)
    bpy.data.images.remove(i)
    return a.reshape(h, w, 4)[::-1].astype(float).copy()


def salvar_imagem(caminho, a):
    h, w = a.shape[:2]
    b = np.ones((h, w, 4), "f4")
    b[..., : a.shape[2]] = np.clip(a, 0, 1)
    i = bpy.data.images.new("saida", w, h, alpha=True)
    i.pixels.foreach_set(b[::-1].ravel())
    i.filepath_raw, i.file_format = str(Path(caminho).resolve()), "PNG"
    i.save()
    bpy.data.images.remove(i)


def coordenadas(obj, chave=None):
    n = len(obj.data.vertices)
    a = np.empty(n * 3, "f4")
    if chave:
        blocos = obj.data.shape_keys.key_blocks
        if chave not in blocos:
            raise SystemExit("%s nao tem a shape key '%s'. Tem: %s" % (obj.name, chave, ", ".join(k.name for k in blocos)))
        blocos[chave].data.foreach_get("co", a)
    else:
        obj.data.vertices.foreach_get("co", a)
    return a.reshape(-1, 3).astype(float)
