"""Contas de imagem em numpy puro."""
import numpy as np


def suave(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def borrar(im, s):
    """Desfoque gaussiano; raios grandes sao feitos numa copia reduzida."""
    if s <= 0:
        return im
    h, w = im.shape[:2]
    if s > 9 and min(h, w) >= 512:
        k = 8 if s > 24 else 4
        p = im[: h // k * k, : w // k * k].reshape((h // k, k, w // k, k) + im.shape[2:]).mean((1, 3))
        return ampliar(borrar(p, s / k), h, w)
    n = int(3 * s + 1)
    g = np.exp(-np.arange(-n, n + 1) ** 2 / (2 * s * s))
    g /= g.sum()
    for eixo in (0, 1):
        margem = [(0, 0)] * im.ndim
        margem[eixo] = (n, n)
        q = np.pad(im, margem, "edge")
        im = sum(g[i] * np.take(q, np.arange(i, i + im.shape[eixo]), eixo) for i in range(2 * n + 1))
    return im


def ampliar(im, h, w):
    """Aumenta com interpolacao linear."""
    extra = (1,) * (im.ndim - 2)
    a, b = im.shape[:2]
    y = np.clip((np.arange(h) + 0.5) * a / h - 0.5, 0, a - 1.001)
    x = np.clip((np.arange(w) + 0.5) * b / w - 0.5, 0, b - 1.001)
    i, j = y.astype(int), x.astype(int)
    fy, fx = (y - i).reshape((-1, 1) + extra), (x - j).reshape((1, -1) + extra)
    im = im[i] * (1 - fy) + im[i + 1] * fy
    return im[:, j] * (1 - fx) + im[:, j + 1] * fx
