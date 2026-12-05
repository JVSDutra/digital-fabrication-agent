"""Fatia na CLI do Bambu Studio os 3MF exportados pelo SolidWorks (caixa e tampa), sem passar pelo Orca.

Uso: python bambu_fatiar_3mf.py <pasta-nova-absoluta> <Caixa.3mf> <Tampa.3mf> [--bambu "C:/Program Files/Bambu Studio"]

O 3MF do SolidWorks traz só a malha. A CLI precisa de impressora, processo e filamento completos:
sem eles, ou com os JSON de sistema crus, ela fecha sozinha (0xC0000005); com a herança resolvida mas
sem "inherits", recusa ("process not compatible with printer"). Este script resolve a cadeia "inherits"
dos perfis de sistema, grava perfis de usuário que apontam para o perfil de sistema, vira a tampa 180°
no 3MF (torres para cima) e fatia. Só lê a instalação do Bambu; nada é enviado à impressora.
"""
import argparse, json, re, subprocess, zipfile
from pathlib import Path

PRINTER, PROCESS, FILAMENT = 'Bambu Lab A1 0.4 nozzle', '0.20mm Standard @BBL A1', 'Generic PLA @BBL A1'
IDENTITY = 'transform="1.000000 0.000000 0.000000 0.000000 1.000000 0.000000 0.000000 0.000000 1.000000 0.000000 0.000000 0.000000"'


def profiles(bambu, out):
    index = {}
    for f in (bambu / 'resources/profiles/BBL').rglob('*.json'):
        try:
            index[json.loads(f.read_text(encoding='utf-8')).get('name')] = f
        except (ValueError, UnicodeDecodeError):
            pass  # arquivos que não são perfil

    def flat(name):
        d = json.loads(index[name].read_text(encoding='utf-8'))
        base = flat(d['inherits']) if d.get('inherits') else {}
        base.update(d)
        return base

    paths = {}
    for kind, name in (('machine', PRINTER), ('process', PROCESS), ('filament', FILAMENT)):
        d = flat(name)
        d.update({'name': name + ' (agente)', 'inherits': name, 'from': 'User', 'is_custom_defined': '0'})
        if kind != 'machine':
            d['compatible_printers'] = [PRINTER]
        paths[kind] = out / f'{kind}.json'
        paths[kind].write_text(json.dumps(d, indent=1), encoding='utf-8')
    return paths


def flip(src, dst):
    """Gira 180° em X só no posicionamento do item (a malha não muda)."""
    with zipfile.ZipFile(src) as zi, zipfile.ZipFile(dst, 'w', zipfile.ZIP_DEFLATED) as zo:
        for item in zi.infolist():
            data = zi.read(item)
            if item.filename == '3D/3dmodel.model':
                text = data.decode('utf-8')
                assert text.count(IDENTITY) == 1, 'esperava um item sem transformação no 3MF do SolidWorks'
                data = text.replace(IDENTITY, 'transform="1 0 0 0 -1 0 0 0 -1 0 0 0"').encode('utf-8')
            zo.writestr(item, data)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('output'); p.add_argument('box'); p.add_argument('lid')
    p.add_argument('--bambu', default='C:/Program Files/Bambu Studio')
    a = p.parse_args()
    out = Path(a.output)
    if not out.is_absolute():
        raise SystemExit('A pasta nova precisa ser absoluta.')
    out.mkdir(parents=True, exist_ok=False)
    bambu = Path(a.bambu).resolve(strict=True)
    box, lid = Path(a.box).resolve(strict=True), Path(a.lid).resolve(strict=True)
    prof = profiles(bambu, out)
    lid_up = out / (lid.stem + '-virada.3mf')
    flip(lid, lid_up)
    cmd = [str(bambu / 'bambu-studio.exe'), '--slice', '0', '--arrange', '1', '--ensure-on-bed',
           '--load-settings', f"{prof['machine']};{prof['process']}", '--load-filaments', str(prof['filament']),
           '--export-3mf', 'caixa-tampa-bambu.3mf', '--outputdir', str(out), str(box), str(lid_up)]
    r = subprocess.run(cmd, cwd=bambu, capture_output=True, timeout=300)
    (out / 'stdout.log').write_bytes(r.stdout); (out / 'stderr.log').write_bytes(r.stderr)
    gcode = out / 'plate_1.gcode'
    head = gcode.read_text(encoding='utf-8', errors='replace')[:20000] if gcode.is_file() else ''
    found = lambda pattern: (re.search(pattern, head) or [None, None])[1]
    report = {'exit_code': r.returncode, 'printer': PRINTER, 'process': PROCESS, 'filament': FILAMENT,
              'layers': found(r'; total layer number: (\d+)'), 'weight_g': found(r'; total filament weight \[g\] : ([\d.]+)'),
              'print_time': found(r'; model printing time: ([^;\n]+)'), 'total_time': found(r'total estimated time: ([^\n]+)'),
              'physical_print': False}
    (out / 'resultado.json').write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding='utf-8')
    print(json.dumps(report, indent=2, ensure_ascii=False))
    assert r.returncode == 0 and report['weight_g'], 'fatiamento não concluído; veja stdout.log e stderr.log'


if __name__ == '__main__':
    main()
