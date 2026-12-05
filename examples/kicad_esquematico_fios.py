"""Esquemático do módulo indicador com fios, símbolos de alimentação e bloco de título (estilo datasheet).

Uso: python kicad_esquematico_fios.py <pasta gerada por make_indicator_pcb.py> <pasta nova>
Copia a PCB e o projeto (e o STEP, se houver) da origem, reaproveita os UUIDs dos símbolos (a PCB continua ligada a eles)
e renomeia as redes da PCB para os nomes do novo esquemático: /VIN -> +5V, /GND -> GND.
Não edita a origem nem abre o KiCad. Confira depois com ERC e DRC (paridade) pelo kicad-cli.
"""
import json, re, shutil, sys, uuid
from pathlib import Path

LIB = Path(r'C:/Program Files/KiCad/10.0/share/kicad/symbols')
NAME = 'indicator-demo'
G = 2.54


def uid():
    return str(uuid.uuid4())


def parse(text):  # leitor mínimo de S-expression (mesmo de examples/make_indicator_pcb.py)
    tokens = iter(re.findall(r'"(?:\\.|[^"\\])*"|[()]|[^\s()]+', text))
    def node(first):
        if first != '(':
            return first
        out = []
        for t in tokens:
            if t == ')':
                return out
            out.append(node(t))
        raise ValueError('S-expression incompleta')
    return node(next(tokens))


def dump(v):
    return '(' + ' '.join(map(dump, v)) + ')' if isinstance(v, list) else v


def kids(n, name):
    return [x for x in n if isinstance(x, list) and x and x[0] == name]


def walk(n, name):
    if isinstance(n, list):
        if n and n[0] == name:
            yield n
        for x in n:
            yield from walk(x, name)


def load_symbol(lib_id):
    lib, sym = lib_id.split(':')
    tree = parse((LIB / f'{lib}.kicad_symdir' / f'{sym}.kicad_sym').read_text(encoding='utf-8-sig'))
    s = next(x for x in kids(tree, 'symbol') if json.loads(x[1]) == sym)
    assert not kids(s, 'extends'), lib_id
    s[1] = json.dumps(lib_id)
    pins = {json.loads(kids(p, 'number')[0][1]): (float(kids(p, 'at')[0][1]), float(kids(p, 'at')[0][2]))
            for p in walk(s, 'pin') if kids(p, 'number')}
    return s, pins


def pin_xy(at, angle, mirror, lib_xy):
    """Posição do pino na folha: Y da biblioteca para cima, da folha para baixo; espelho em Y, depois giro anti-horário."""
    x, y = lib_xy[0], -lib_xy[1]
    if mirror:
        x = -x
    for _ in range(int(angle) // 90 % 4):
        x, y = y, -x
    return round(at[0] + x, 4), round(at[1] + y, 4)


def main(src, out):
    src, out = Path(src).resolve(strict=True), Path(out)
    if not out.is_absolute():
        raise SystemExit('A pasta nova precisa ser absoluta.')
    out.mkdir(parents=True, exist_ok=False)
    old = (src / f'{NAME}.kicad_sch').read_text(encoding='utf-8')
    root = re.search(r'\(kicad_sch \(version \d+\) \(generator "eeschema"\) \(uuid "([^"]+)"', old).group(1)
    old_ids = {json.loads(next(p[2] for p in kids(s, 'property') if p[1] == '"Reference"')): json.loads(kids(s, 'uuid')[0][1])
               for s in kids(parse(old), 'symbol')}  # símbolos da folha; os da biblioteca ficam dentro de lib_symbols
    for ref in ('J1', 'R1', 'D1', 'H1', 'H2', 'H3', 'H4'):
        assert ref in old_ids, ref

    X, Y = 81.28, 66.04  # canto do circuito, centralizado na folha A5
    defs, pins, items, wires = {}, {}, [], []

    def sym(lib_id, ref, value, at, angle=0, mirror=False, props=(), hide_ref=False, bom=True):
        if lib_id not in defs:
            defs[lib_id], pins[lib_id] = load_symbol(lib_id)
        u = old_ids.get(ref, uid())
        txt = []
        for (name, val, px, py, hide, just) in [('Reference', ref) + props[0], ('Value', value) + props[1],
                                                 ('Footprint', FOOT.get(ref, ''), at[0], at[1], True, ''),
                                                 ('Datasheet', '', at[0], at[1], True, '')]:
            eff = '(effects (font (size 1.27 1.27))' + (f' (justify {just})' if just else '') + (' (hide yes)' if hide else '') + ')'
            txt.append(f'(property "{name}" {json.dumps(val, ensure_ascii=False)} (at {px} {py} {angle % 180}) {eff})')  # o campo gira junto com o símbolo: compensa para ficar na horizontal
        pin_ids = ' '.join(f'(pin "{n}" (uuid "{uid()}"))' for n in pins[lib_id])
        items.append(f'(symbol (lib_id "{lib_id}") (at {at[0]} {at[1]} {angle})' + (' (mirror y)' if mirror else '') +
                     f' (unit 1) (exclude_from_sim no) (in_bom {"yes" if bom else "no"}) (on_board yes) (dnp no) (uuid "{u}") '
                     + ' '.join(txt) + ' ' + pin_ids +
                     f' (instances (project "{NAME}" (path "/{root}" (reference "{ref}") (unit 1)))))')
        return {n: pin_xy(at, angle, mirror, p) for n, p in pins[lib_id].items()}

    def wire(*pts):
        for a, b in zip(pts, pts[1:]):
            wires.append(f'(wire (pts (xy {a[0]} {a[1]}) (xy {b[0]} {b[1]})) (stroke (width 0) (type default)) (uuid "{uid()}"))')

    def dot(p):
        items.append(f'(junction (at {p[0]} {p[1]}) (diameter 0) (color 0 0 0 0) (uuid "{uid()}"))')

    def text(s, p, size=1.27, bold=False):
        items.append(f'(text {json.dumps(s, ensure_ascii=False)} (exclude_from_sim no) (at {p[0]} {p[1]} 0) (effects (font (size {size} {size})'
                     + (' (bold yes)' if bold else '') + f') (justify left bottom)) (uuid "{uid()}"))')

    global FOOT
    FOOT = {'J1': 'Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical',
            'R1': 'Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal',
            'D1': 'LED_THT:LED_D5.0mm', **{f'H{i}': 'MountingHole:MountingHole_2.2mm_M2' for i in range(1, 5)}}
    n = iter(range(1, 20))

    # J1 espelhado: pinos para a direita, corpo à esquerda (entrada à esquerda, como num datasheet)
    j1 = sym('Connector_Generic:Conn_01x02', 'J1', '5V_IN', (X, Y),
             mirror=True, props=((X - 1.27, Y - 2.54, False, ''), (X - 1.27, Y + 5.08, False, '')))
    r1 = sym('Device:R', 'R1', '1k', (X + 10 * G, Y), angle=90,
             props=((X + 10 * G, Y - 2.54, False, ''), (X + 10 * G, Y + 2.54, False, '')))
    d1 = sym('Device:LED', 'D1', 'LED_RED', (X + 15 * G, Y + 3.81), angle=90,
             props=((X + 18 * G, Y + 3.81 - 1.27, False, ''), (X + 18 * G, Y + 3.81 + 1.27, False, '')))
    a5, af = (X + 4 * G, Y), (X + 6 * G, Y)          # nó +5V e PWR_FLAG no trilho
    gj, gd = (X + 3 * G, Y + 6 * G), (d1['1'][0], Y + 6 * G)
    sym('power:+5V', f'#PWR0{next(n)}', '+5V', a5, props=((a5[0], a5[1] + 6.35, True, ''), (a5[0], a5[1] - 3.81, False, '')), bom=False)
    sym('power:PWR_FLAG', f'#FLG0{next(n)}', 'PWR_FLAG', af, angle=180,
        props=((af[0], af[1] + 6.35, True, ''), (af[0], af[1] + 5.08, False, '')), bom=False)
    for p in (gj, gd):
        sym('power:GND', f'#PWR0{next(n)}', 'GND', p, props=((p[0], p[1] + 6.35, True, ''), (p[0], p[1] + 3.81, False, '')), bom=False)
    gf, gq = (X + 3 * G, Y + G), (X + 3 * G, Y + 4 * G)  # canto do GND e PWR_FLAG no trecho vertical, virada para a esquerda
    sym('power:PWR_FLAG', f'#FLG0{next(n)}', 'PWR_FLAG', gq, angle=90,
        props=((gq[0], gq[1], True, ''), (gq[0] - 3 * G, gq[1] + 2.54, False, '')), bom=False)

    wire(j1['1'], a5, af, r1['1'])
    dot(a5); dot(af)
    wire(r1['2'], d1['2'])
    items.append(f'(label "LED_A" (at {r1["2"][0] + 1.27} {Y} 0) (effects (font (size 1.27 1.27)) (justify left bottom)) (uuid "{uid()}"))')
    wire(d1['1'], gd)
    wire(j1['2'], gf, gq, gj)
    dot(gq)

    for i in range(1, 5):
        sym('Mechanical:MountingHole', f'H{i}', 'M2', (X + (2 + 4 * (i - 1)) * G, Y + 12 * G),
            props=((X + (2 + 4 * (i - 1)) * G, Y + 10 * G, False, ''), (X + (2 + 4 * (i - 1)) * G, Y + 14 * G, False, '')), bom=False)
    text('Furos de fixação M2 (sem ligação elétrica)', (X - 2 * G, Y + 9.5 * G))
    text('Módulo indicador: entrada 5 V, LED vermelho', (X - 2 * G, Y - 7 * G), 1.8, True)
    text('I_LED ≈ (5 V − 2 V) / 1 kΩ ≈ 3 mA', (X - 2 * G, Y - 5 * G))

    title = ('(title_block (title "Módulo indicador LED") (date "2026-12-04") (rev "05") '
             '(company "Digital Fabrication Agent") (comment 1 "Exemplo 3: KiCad → caixa no SolidWorks → CAM no FlatCAM"))')
    sch = (f'(kicad_sch (version 20250114) (generator "eeschema") (uuid "{root}") (paper "A5") {title} (lib_symbols '
           + ' '.join(dump(s) for s in defs.values()) + ') ' + ' '.join(items + wires) +
           f' (sheet_instances (path "/" (page "1"))))')
    (out / f'{NAME}.kicad_sch').write_text(sch, encoding='utf-8')
    for f in (f'{NAME}.kicad_pro', 'indicator.step', 'design.json'):
        if (src / f).exists():
            shutil.copyfile(src / f, out / f)
    pcb = (src / f'{NAME}.kicad_pcb').read_text(encoding='utf-8')
    assert '"/VIN"' in pcb and '"/GND"' in pcb, 'PCB sem as redes /VIN e /GND'
    (out / f'{NAME}.kicad_pcb').write_text(pcb.replace('"/VIN"', '"+5V"').replace('"/GND"', '"GND"'), encoding='utf-8')
    print(out / f'{NAME}.kicad_sch')


if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    main(*sys.argv[1:])
