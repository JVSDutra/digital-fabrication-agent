"""Gira o G-code (e opcionalmente os furos) da face B quando a placa virada ficou torta. Nao opera maquina.

Uso: python girar_face_b.py --desvio 1.1 --distancia 52.8 --sentido horario --pivo 56.8 3.4 --skew 1.4 B1.nc B2.nc
  --desvio/--distancia: catetos medidos entre dois furos (angulo = atan(desvio / distancia))
  --sentido: para onde a PLACA ficou girada, vista de cima
  --pivo: furo usado como zero, em coordenadas da placa SEM skew
  --skew: skew em X ja aplicado nos arquivos de entrada (0 se nenhum)
Para cada ponto: tira o skew, gira em torno do pivo, reaplica o skew. Grava um arquivo novo ao lado.
Sempre parta do arquivo original, nunca de um ja girado. Teste: python girar_face_b.py --teste
"""
import argparse
import math
import re
from pathlib import Path

XY = re.compile(r'X(-?[\d.]+)\s*Y(-?[\d.]+)')


def transformar(x, y, ang, pivo, skew):
    """ang em graus, positivo = anti-horario."""
    k = math.tan(math.radians(skew))
    a = math.radians(ang)
    dx, dy = x - y * k - pivo[0], y - pivo[1]
    nx = pivo[0] + dx * math.cos(a) - dy * math.sin(a)
    ny = pivo[1] + dx * math.sin(a) + dy * math.cos(a)
    return nx + ny * k, ny


def converter(linha, ang, pivo, skew):
    if linha.startswith('('):
        return linha
    assert not re.match(r'\s*G0?[23]\b', linha), 'arco nao suportado: ' + linha
    assert bool(re.search(r'X\s*-?\d', linha)) == bool(re.search(r'Y\s*-?\d', linha)), \
        'movimento com so X ou so Y nao suportado: ' + linha
    m = XY.search(linha)
    if not m:
        return linha
    x, y = transformar(float(m[1]), float(m[2]), ang, pivo, skew)
    return f'{linha[:m.start()]}X{x:.4f} Y{y:.4f}{linha[m.end():]}'


def teste():
    pivo = (56.8, 3.4)
    zero = transformar(pivo[0] + pivo[1] * math.tan(math.radians(1.4)), pivo[1], 2.38, pivo, 1.4)
    assert math.dist(zero, (56.883, 3.4)) < 1e-3, zero  # o furo de zero nao se move
    assert math.dist(transformar(1, 0, 90, (0, 0), 0), (0, 1)) < 1e-9  # positivo = anti-horario
    ida = transformar(10, 20, 2.38, pivo, 1.4)
    assert math.dist(transformar(*ida, -2.38, pivo, 1.4), (10, 20)) < 1e-9
    assert converter('G01 X1.0 Y0.0 F270', 90, (0, 0), 0) == 'G01 X0.0000 Y1.0000 F270'
    print('teste OK')


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('arquivos', nargs='*')
    p.add_argument('--desvio', type=float)
    p.add_argument('--distancia', type=float)
    p.add_argument('--sentido', choices=['horario', 'antihorario'])
    p.add_argument('--pivo', type=float, nargs=2)
    p.add_argument('--skew', type=float, default=0.0)
    p.add_argument('--teste', action='store_true')
    a = p.parse_args()
    if a.teste:
        return teste()
    if None in (a.desvio, a.distancia, a.sentido, a.pivo) or not a.arquivos:
        p.error('informe --desvio, --distancia, --sentido, --pivo e os arquivos')
    graus = math.degrees(math.atan2(abs(a.desvio), abs(a.distancia)))
    ang = graus if a.sentido == 'antihorario' else -graus
    for nome in map(Path, a.arquivos):
        assert '_giro' not in nome.name, f'{nome.name}: ja foi girado, use o original'
        linhas = [converter(l, ang, a.pivo, a.skew) for l in nome.read_text().splitlines()]
        pts = [(float(x), float(y)) for l in linhas if not l.startswith('(') for x, y in XY.findall(l)]
        saida = nome.with_name(f'{nome.stem}_giro{graus:.2f}{"ccw" if ang > 0 else "cw"}{nome.suffix}')
        saida.write_text('\n'.join(linhas) + '\n')
        xs, ys = zip(*pts)
        print(saida.name, f'X {min(xs):.3f}..{max(xs):.3f} Y {min(ys):.3f}..{max(ys):.3f}')
    k = math.tan(math.radians(a.skew))
    print(f'zero (nao muda): G92 X{a.pivo[0] + a.pivo[1] * k:.3f} Y{a.pivo[1]:.3f}')
    print('cabecalhos "range" do arquivo nao sao atualizados; use os limites impressos acima')


if __name__ == '__main__':
    main()
