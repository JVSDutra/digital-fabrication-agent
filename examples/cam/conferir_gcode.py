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


def ler(path, espera):
    x = y = None
    z = 1.0
    cortes = []
    modo = None
    linhas = [l.strip() for l in path.read_text(errors='replace').splitlines() if l.strip() and not l.startswith('(')]
    for i, l in enumerate(linhas):
        assert not re.match(r'G0?[23]\b', l), f'{path.name}: arco, nao avaliado'
        if re.match(r'M0?3\b', l):
            m = re.match(r'G0?4 P([\d.]+)', linhas[i + 1] if i + 1 < len(linhas) else '')
            # GRBL: P em segundos; P1000 esperaria mil segundos.
            assert m and abs(float(m[1]) - espera) < 1e-6, f'{path.name}: falta G4 P{espera} depois do M03'
        nx, ny, za = x, y, z
        g = re.search(r'G0?([01])(?!\d)', l)
        modo = int(g[1]) if g else modo
        for k, v in re.findall(r'([XYZ])\s*(-?\d+\.?\d*)', l):
            if k == 'X':
                nx = float(v)
            elif k == 'Y':
                ny = float(v)
            else:
                z = float(v)
        if modo == 0 and ((nx, ny) != (x, y) or z < za):
            assert min(za, z) > 0, f'{path.name}: rapido com a ferramenta abaixada: {l}'
        if (nx, ny) != (x, y):
            if z < 0 and None not in (x, y):
                cortes.append((x, y, nx, ny))
        x, y = nx, ny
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
