"""Gira o G-code da face B quando a placa virada ficou torta. Nao opera maquina.

Uso: python girar_face_b.py --desvio 1.1 --distancia 52.8 --sentido horario --pivo 56.8 3.4 --skew 1.4 B1.nc B2.nc
  --desvio/--distancia: catetos medidos entre dois furos (angulo = atan(desvio / distancia))
  --sentido: para onde a PLACA ficou girada, vista de cima
  --pivo: furo usado como zero, em coordenadas da placa SEM skew
  --skew: skew em X ja aplicado nos arquivos de entrada (0 se nenhum)
Para cada ponto: tira o skew, gira em torno do pivo, reaplica o skew. Grava um arquivo novo ao lado.
So aceita G0/G1 absolutos em mm, com X e Y juntos (como o GRBL_11 do FlatCAM); qualquer outra coisa
aborta antes de gravar. Nao converte Excellon.
Sempre parta do arquivo original, nunca de um ja girado. Teste: python girar_face_b.py --teste
"""
import argparse
import math
import re
from pathlib import Path

NUM = r'(-?\d+(?:\.\d+)?)'
XY = re.compile(rf'X{NUM}\s*Y{NUM}')
G_OK = {0, 1, 4, 17, 21, 90, 94}


def transformar(x, y, ang, pivo, skew):
    """ang em graus, positivo = anti-horario."""
    k = math.tan(math.radians(skew))
    a = math.radians(ang)
    dx, dy = x - y * k - pivo[0], y - pivo[1]
    nx = pivo[0] + dx * math.cos(a) - dy * math.sin(a)
    ny = pivo[1] + dx * math.sin(a) + dy * math.cos(a)
    return nx + ny * k, ny


def converter(linha, ang, pivo, skew):
    codigo = re.sub(r'\([^)]*\)|;.*', '', linha).upper()
    if not codigo.strip():
        return linha
    ruins = [g for g in re.findall(r'G\s*(\d+(?:\.\d+)?)', codigo) if float(g) not in G_OK]
    assert not ruins, f'G{ruins[0]} nao suportado: {linha}'
    if not re.search(r'[XYIJR]', codigo):
        return linha
    assert len(XY.findall(linha)) == 1 and len(re.findall(r'[XY]', codigo)) == 2 and not re.search(r'[IJR]', codigo), \
        'so movimento linear com "X.. Y.." juntos: ' + linha
    m = XY.search(linha)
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
    for ruim in ('G01 Y0 X1', 'G53 G0 X0 Y0', 'G91', 'G01 X1', 'N10 G2 X1 Y0 I1 J0', 'G01 X 1 Y 0'):
        try:
            converter(ruim, 1, (0, 0), 0)
        except AssertionError:
            continue
        raise AssertionError('deveria recusar: ' + ruim)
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
