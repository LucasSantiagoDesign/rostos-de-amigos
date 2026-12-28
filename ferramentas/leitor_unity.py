"""Le so os pedacos necessarios do data.unity3d (UnityFS), sem descompactar os varios GB do jogo."""
import bisect
import struct
from concurrent.futures import ThreadPoolExecutor

import lz4.block


class PacoteUnity:
    def __init__(self, caminho):
        self.caminho = str(caminho)
        with open(self.caminho, "rb") as f:
            if f.read(8) != b"UnityFS\0":
                raise ValueError("Nao e um arquivo UnityFS: " + self.caminho)
            versao = struct.unpack(">I", f.read(4))[0]
            self._texto(f)
            self.versao_unity = self._texto(f)
            tamanho, comp, descomp, flags = struct.unpack(">QIII", f.read(20))
            if versao >= 7:
                self._alinhar(f)
            if flags & 0x80:  # indice no fim do arquivo
                pos = f.tell()
                f.seek(tamanho - comp)
                indice = f.read(comp)
                f.seek(pos)
            else:
                indice = f.read(comp)
            if flags & 0x200:
                self._alinhar(f)
            inicio = f.tell()
        tipo = flags & 0x3F
        if tipo in (2, 3):
            indice = lz4.block.decompress(indice, uncompressed_size=descomp)
        elif tipo != 0:
            raise ValueError("Compressao do indice nao suportada: %d" % tipo)

        o = 16
        n = struct.unpack_from(">I", indice, o)[0]
        o += 4
        self.blocos = []
        for _ in range(n):
            self.blocos.append(struct.unpack_from(">IIH", indice, o))
            o += 10
        n = struct.unpack_from(">I", indice, o)[0]
        o += 4
        self.arquivos = {}
        for _ in range(n):
            pos, tam, _flag = struct.unpack_from(">QQI", indice, o)
            o += 20
            fim = indice.index(b"\0", o)
            self.arquivos[indice[o:fim].decode()] = (pos, tam)
            o = fim + 1
        self._d, self._c = [0], [inicio]  # onde cada bloco comeca: descompactado / no disco
        for descomp, comp, _f in self.blocos:
            self._d.append(self._d[-1] + descomp)
            self._c.append(self._c[-1] + comp)

    @staticmethod
    def _texto(f):
        b = b""
        while (c := f.read(1)) not in (b"\0", b""):
            b += c
        return b.decode()

    @staticmethod
    def _alinhar(f):
        f.seek((f.tell() + 15) & ~15)

    def ler(self, nome, inicio=0, tamanho=None):
        pos, total = self.arquivos[nome]
        tamanho = total - inicio if tamanho is None else tamanho
        if inicio + tamanho > total:
            raise ValueError("Leitura fora de " + nome)
        a, b = pos + inicio, pos + inicio + tamanho
        i, j = bisect.bisect_right(self._d, a) - 1, bisect.bisect_left(self._d, b)
        with open(self.caminho, "rb") as f:
            f.seek(self._c[i])
            bruto = f.read(self._c[j] - self._c[i])

        def abrir(k):
            descomp, _comp, flags = self.blocos[k]
            pedaco = bruto[self._c[k] - self._c[i]: self._c[k + 1] - self._c[i]]
            tipo = flags & 0x3F
            if tipo == 0:
                return pedaco
            if tipo not in (2, 3):
                raise ValueError("Compressao nao suportada: %d" % tipo)
            return lz4.block.decompress(pedaco, uncompressed_size=descomp)

        with ThreadPoolExecutor(8) as ex:
            tudo = b"".join(ex.map(abrir, range(i, j)))
        return tudo[a - self._d[i]: b - self._d[i]]
