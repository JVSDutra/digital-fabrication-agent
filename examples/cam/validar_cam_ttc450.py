"""Validador restrito aos G0/G1 absolutos em mm emitidos nesta demo, sem executar G-code.

Recusa arcos, coordenadas incrementais e outros dialetos; nao e simulador de colisao.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re


class InvalidGcode(ValueError):
    pass


def inspect(text,job):
    pos={'X':None,'Y':None,'Z':None}
    units=absolute=False
    motion=None;feed=None;spindle=None;first_z=None;first_xy_z=None
    points=[];cuts=[];errors=[];feeds_xy=set();feeds_z=set();speeds=set();dwells=[]
    for number,raw in enumerate(text.splitlines(),1):
        line=re.sub(r'\([^)]*\)','',raw).split(';',1)[0].strip().upper()
        if not line or line=='%':
            continue
        words=re.findall(r'([A-Z])\s*([-+]?(?:\d+(?:\.\d*)?|\.\d+))',line)
        residue=re.sub(r'([A-Z])\s*([-+]?(?:\d+(?:\.\d*)?|\.\d+))','',line).strip()
        if residue:
            errors.append(f'L{number}: texto nao interpretado: {residue}')
        values={}
        is_dwell=any(letter=='G' and float(value)==4 for letter,value in words)
        if is_dwell and (any(letter in 'XYZ' for letter,value in words) or sum(letter=='P' for letter,value in words)!=1):
            errors.append(f'L{number}: G4 deve ter um P e nenhuma coordenada')
        for letter,value in words:
            value=float(value)
            if letter=='G':
                if value==21:units=True
                elif value==90:absolute=True
                elif value in (0,1):motion=int(value)
                elif value not in (4,17,94):errors.append(f'L{number}: G{value:g} fora do dialeto validado')
            elif letter=='M':
                if value in (3,5):spindle=int(value)
                elif value not in (2,30):errors.append(f'L{number}: M{value:g} nao aceito')
            elif letter=='F':feed=value
            elif letter=='S':
                speeds.add(value)
                if value!=12000:errors.append(f'L{number}: spindle {value:g}, esperado 12000')
            elif letter in 'XYZ':values[letter]=value
            elif letter=='P':
                if not is_dwell or value<0 or value>job.get('max_dwell_seconds',0):errors.append(f'L{number}: dwell fora do plano ou P sem G4')
                dwells.append(value)
            else:errors.append(f'L{number}: palavra {letter} nao aceita')
        if not values:
            continue
        if not units or not absolute or motion not in (0,1):
            errors.append(f'L{number}: movimento sem G21/G90/G0 ou G1 conhecido')
        before=pos.copy();pos.update(values)
        if first_z is None and 'Z' in values:first_z=values['Z']
        changed=any(values[k]!=before[k] for k in values)
        xy_changed=any(k in values and values[k]!=before[k] for k in 'XY')
        if xy_changed and first_xy_z is None:first_xy_z=before['Z']
        z=pos['Z']
        if motion==0 and xy_changed and (before['Z'] is None or z is None or min(before['Z'],z)<2-.0001):
            errors.append(f'L{number}: rapido XY sem Z >= 2 mm estabelecido')
        if z is not None and z<job['cut_z']-.0001:
            errors.append(f'L{number}: profundidade {z} excede {job["cut_z"]}')
        if motion==0 and changed and z is not None and z<0:
            errors.append(f'L{number}: G0 abaixo da superficie')
        if motion==1 and changed:
            if spindle!=3:errors.append(f'L{number}: corte sem M3 estabelecido')
            if xy_changed:
                feeds_xy.add(feed)
                if 'feed_xy' in job and feed!=job['feed_xy']:
                    errors.append(f'L{number}: F XY {feed}, esperado {job["feed_xy"]}')
            if 'Z' in values and values['Z']!=before['Z']:
                feeds_z.add(feed)
                if feed!=job['feed_z']:errors.append(f'L{number}: F Z {feed}, esperado {job["feed_z"]}')
            if z is not None and z<0 and pos['X'] is not None and pos['Y'] is not None:
                cuts.append([pos['X'],pos['Y'],z])
        points.append([pos['X'],pos['Y'],pos['Z'],motion])
    if not cuts:errors.append('Nenhum ponto de corte encontrado')
    if pos['Z']!=15:errors.append(f'Z final {pos["Z"]}, esperado 15')
    if spindle!=5:errors.append('Spindle nao termina em M5')
    if speeds!={12000}:errors.append(f'Rotacoes inesperadas: {speeds}')
    if 'expected_start_z' in job and first_xy_z!=job['expected_start_z']:
        errors.append(f'Z antes do primeiro XY {first_xy_z}, esperado {job["expected_start_z"]}')
    if errors:raise InvalidGcode('\n'.join(errors[:20]))
    return {'validated_dialect':'G0/G1, G21, G90, G17, G94; outros movimentos recusados',
            'cut_bounds_mm':{'min':[min(p[i] for p in cuts) for i in range(3)],'max':[max(p[i] for p in cuts) for i in range(3)]},
            'first_z_command':first_z,'z_before_first_xy':first_xy_z,'end_z':pos['Z'],'spindle_end':'M5','spindle_rpm':sorted(speeds),
            'cut_feed_xy':sorted(feeds_xy),'plunge_feed_z':sorted(feeds_z),'line_count':len(text.splitlines()),
            'dwell_seconds':dwells,
            'cut_points':cuts,'motion_points':points,
            'limits':'Nao simula fixadores, desnivel da placa, limites reais TTC450, flexao ou colisao 3D.'}


def self_test():
    job={'cut_z':-.2,'feed_xy':90,'feed_z':50,'max_dwell_seconds':2}
    good='G21\nG90\nG17\nG94\nG0 Z15\nG0 X1 Y1\nM3 S12000\nG0 Z2\nG1 Z-.2 F50\nG1 X2 Y1 F90\nG0 Z2\nM5\nG0 Z15\n'
    inspect(good,job)
    inspect(good.replace('G1 X2 Y1 F90','G1 X2 Y1 F90\nG0 X2 Y1'),job)  # comando sem deslocamento
    cases=[good.replace('G90','G91'),good.replace('G21','G20'),good.replace('S12000','S10000'),
           good.replace('G1 X2','G2 X2'),good.replace('F50','F80'),good.replace('G0 Z2\nM5','G0 X5\nM5'),
           good.replace('G0 Z15\nG0 X1','G0 X1',1),good.replace('Z-.2','Z-.3'),good.replace('M3 S12000','M3 S12000\nG4 P1000'),
           good.replace('M3 S12000','M3 S12000\nG4 P2 X10'),good.replace('M3 S12000','M3 S12000\nG4'),
           good.replace('G0 Z2\nG1 Z-.2','G1 Z0 F999\nG1 Z-.2')]
    for bad in cases:
        try:inspect(bad,job)
        except InvalidGcode:continue
        raise AssertionError('Fixture invalida foi aceita')
    print('ok: dialeto, unidades, modos, rotacao, avancos, Z rapido e profundidade')


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--folder');p.add_argument('--self-test',action='store_true')
    p.add_argument('--report-name',default='validacao-gcode.json')
    a=p.parse_args()
    if a.self_test:self_test()
    if not a.folder:return
    folder=Path(a.folder).resolve(strict=True)
    plan=json.loads((folder/'plano-cam.json').read_text(encoding='utf-8'))
    reports={}
    for job in plan['jobs']:
        job['max_dwell_seconds']=plan['engineering_choices_not_from_user'].get('drill_dwell_seconds',0) if job.get('asynchronous') else 0
        start_key='drill_start_z' if job.get('asynchronous') else 'geometry_start_z'
        if start_key in plan['engineering_choices_not_from_user']:
            job['expected_start_z']=plan['engineering_choices_not_from_user'][start_key]
        path=folder/(job['name']+'.nc')
        b=path.read_bytes()
        report=inspect(b.decode('utf-8-sig'),job)
        report['sha256']=hashlib.sha256(b).hexdigest()
        reports[path.name]=report
    if Path(a.report_name).name!=a.report_name:raise ValueError('Use apenas nome de arquivo para o relatorio')
    target=folder/a.report_name
    if target.exists():raise FileExistsError(target)
    target.write_text(json.dumps(reports,indent=2),encoding='utf-8')
    print(f'ok: {len(reports)} programas verificados; sem execucao fisica')


if __name__=='__main__':main()
