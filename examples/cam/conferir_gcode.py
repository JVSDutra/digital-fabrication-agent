"""Confere G-codes GRBL do FlatCAM antes de fresar. Nao opera maquina.

Uso: python conferir_gcode.py <pasta com .nc> --largura 60 --altura 44 [--espera 1]
Origem esperada no canto inferior esquerdo da placa. Arquivo de contorno: nome com "contorno" ou "Edge".
Confere: pausa G4 depois de cada M03, nenhum rapido com a ferramenta abaixada, sem arcos (nao avaliados),
contorno fora da placa; e informa a inclinacao entre os eixos (skew) medida nos cortes.
Contorno com skew: informe --skew. Rode ANTES de girar_face_b.py (giro nao e descontado) e saiba que so
o centro da fresa e testado, nao o raio nem as pontes.
"""
import argparse
import math
import re
import statistics
from pathlib import Path


G_OK = {0, 1, 4, 17, 21, 90, 94}
PALAVRAS = re.compile(r'(?:\s*[GMXYZFSPT]-?\d+(?:\.\d+)?)*\s*')


def palavras(linha):
    """[(letra, numero)] de um bloco. Aceita so o subconjunto do FlatCAM: comentario em linha propria,
    maiusculas, sem arcos, sem G53/G91/G20. O resto e recusado, em vez de interpretado pela metade."""
    if re.fullmatch(r'\s*\([^()]*\)\s*', linha):
        return []
    assert PALAVRAS.fullmatch(linha), f'bloco nao suportado: {linha!r}'
    w = [(k, float(v)) for k, v in re.findall(r'([A-Z])(-?\d+(?:\.\d+)?)', linha)]
    for k, v in w:
        assert k != 'G' or v in G_OK, f'G{v:g} nao suportado: {linha!r}'
    for eixo in 'XYZ':
        assert sum(k == eixo for k, _ in w) <= 1, f'eixo repetido: {linha!r}'
    return w


def ler(path, espera):
    """Trechos (x0, y0, x1, y1) percorridos abaixo da superficie (Z < 0), inclusive mergulhos."""
    x = y = None
    z = 1.0
    modo = 0  # padrao do GRBL
    cortes = []
    blocos = [w for w in (palavras(l.rstrip()) for l in path.read_text(errors='replace').splitlines()) if w]
    for i, w in enumerate(blocos):
        if ('M', 3) in w:
            # GRBL: P em segundos; P1000 esperaria mil segundos.
            prox = dict(blocos[i + 1]) if i + 1 < len(blocos) else {}
            assert prox.get('G') == 4 and abs(prox.get('P', -1) - espera) < 1e-6, \
                f'{path.name}: falta G4 P{espera} depois do M03'
        for k, v in w:
            if k == 'G' and v in (0, 1):
                modo = v
        d = dict(w)
        nx, ny, nz = d.get('X', x), d.get('Y', y), d.get('Z', z)
        moveu = (nx, ny) != (x, y)
        if modo == 0 and (moveu or nz < z):
            assert min(z, nz) > 0, f'{path.name}: rapido com a ferramenta abaixada'
        if min(z, nz) < 0 and (moveu or nz != z):
            assert None not in (nx, ny), f'{path.name}: desce antes de posicionar X e Y'
            # recorta a parte do movimento abaixo da superficie
            t0, t1 = 0.0, 1.0
            if z >= 0:
                t0 = z / (z - nz)
            if nz >= 0:
                t1 = z / (z - nz)
            ax, ay = (nx, ny) if x is None or y is None else (x, y)
            cortes.append((ax + (nx - ax) * t0, ay + (ny - ay) * t0, ax + (nx - ax) * t1, ay + (ny - ay) * t1))
        x, y, z = nx, ny, nz
    return cortes


def entra(x0, y0, x1, y1, largura, altura):
    """O segmento passa por dentro do retangulo? (Liang-Barsky, borda nao conta)"""
    t0, t1 = 0.0, 1.0
    for p, q in ((x0 - x1, x0), (x1 - x0, largura - x0), (y0 - y1, y0), (y1 - y0, altura - y0)):
        if p == 0:
            if q <= 0:
                return False
        elif p < 0:
            t0 = max(t0, q / p)
        else:
            t1 = min(t1, q / p)
    return t0 < t1


def skew(cortes):
    vert, horiz = [], []
    for x0, y0, x1, y1 in cortes:
        dx, dy = x1 - x0, y1 - y0
        if math.hypot(dx, dy) < 3:
            continue
        for destino, a in ((vert, math.degrees(math.atan2(dx, dy))), (horiz, math.degrees(math.atan2(dy, dx)))):
            a = (a + 90) % 180 - 90
            if abs(a) < 4:
                destino.append(a)
    if vert and horiz:
        return round(statistics.median(vert) + statistics.median(horiz), 3)
    return None


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('pasta')
    p.add_argument('--largura', type=float, required=True)
    p.add_argument('--altura', type=float, required=True)
    p.add_argument('--espera', type=float, default=1.0)
    p.add_argument('--skew', type=float, default=0.0, help='skew em X ja aplicado, para a checagem do contorno')
    a = p.parse_args()
    k = math.tan(math.radians(a.skew))
    arquivos = sorted(Path(a.pasta).glob('*.nc'))
    assert arquivos, 'nenhum .nc na pasta'
    for f in arquivos:
        cortes = ler(f, a.espera)
        if re.search('contorno|edge', f.name, re.I):
            assert not any(entra(x0 - y0 * k, y0, x1 - y1 * k, y1, a.largura, a.altura) for x0, y0, x1, y1 in cortes), \
                f'{f.name}: o contorno entra na placa'
        print(f.name, 'cortes', len(cortes), 'skew', skew(cortes))
    print('OK')


if __name__ == '__main__':
    main()
