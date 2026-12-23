"""Confere G-codes GRBL do FlatCAM antes de fresar. Nao opera maquina.

Uso: python conferir_gcode.py <pasta com .nc> --largura 60 --altura 44 [--espera 1]
Origem esperada no canto inferior esquerdo da placa. Arquivo de contorno: nome com "contorno" ou "Edge".
Confere: pausa G4 depois de cada M03, nenhum rapido com a ferramenta abaixada, sem arcos (nao avaliados),
contorno fora da placa; e informa a inclinacao entre os eixos (skew) medida nos cortes.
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
    linhas = [l.strip() for l in path.read_text(errors='replace').splitlines() if l.strip() and not l.startswith('(')]
    for i, l in enumerate(linhas):
        assert not re.match(r'G0?[23]\b', l), f'{path.name}: arco, nao avaliado'
        if re.match(r'M0?3\b', l):
            m = re.match(r'G0?4 P([\d.]+)', linhas[i + 1] if i + 1 < len(linhas) else '')
            # GRBL: P em segundos; P1000 esperaria mil segundos.
            assert m and abs(float(m[1]) - espera) < 1e-6, f'{path.name}: falta G4 P{espera} depois do M03'
        nx, ny = x, y
        for k, v in re.findall(r'([XYZ])\s*(-?\d+\.?\d*)', l):
            if k == 'X':
                nx = float(v)
            elif k == 'Y':
                ny = float(v)
            else:
                z = float(v)
        if (nx, ny) != (x, y):
            assert not (re.match(r'G0?0\b', l) and z <= 0), f'{path.name}: rapido com a ferramenta abaixada'
            if z < 0 and None not in (x, y):
                cortes.append((x, y, nx, ny))
        x, y = nx, ny
    return cortes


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
    a = p.parse_args()
    arquivos = sorted(Path(a.pasta).glob('*.nc'))
    assert arquivos, 'nenhum .nc na pasta'
    for f in arquivos:
        cortes = ler(f, a.espera)
        if re.search('contorno|edge', f.name, re.I):
            assert not any(0 < x < a.largura and 0 < y < a.altura for c in cortes for x, y in (c[:2], c[2:])), \
                f'{f.name}: o contorno entra na placa'
        print(f.name, 'cortes', len(cortes), 'skew', skew(cortes))
    print('OK')


if __name__ == '__main__':
    main()
