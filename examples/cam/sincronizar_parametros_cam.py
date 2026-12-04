"""Alinha parametros editaveis do FlatCAM aos oito G-codes ja conferidos.

Nao recalcula trajetorias. Recusa divergencia de largura/profundidade e grava
uma entrega nova, preservando projeto e programas de origem. Nao opera maquina.
"""
import argparse
import hashlib
import json
import lzma
import math
from pathlib import Path
import shutil


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def synchronize(project, codes, config, output):
    project=Path(project).resolve(strict=True)
    codes=Path(codes).resolve(strict=True)
    config=Path(config).resolve(strict=True)
    output=Path(output)
    if not output.is_absolute():
        raise ValueError('Pasta absoluta nova obrigatoria.')
    bank=json.loads(config.read_text(encoding='utf-8'))
    plan=json.loads((codes/'plano-cam.json').read_text(encoding='utf-8'))
    data=json.loads(lzma.decompress(project.read_bytes()))
    objects={obj['options']['name']:obj for obj in data['objs']}
    common=bank['comum']
    shared=dict(travelz=common['travel_z'],endz=common['end_z'],startz=15,
                toolchange=False,toolchangez=15,spindlespeed=common['spindle'],
                multidepth=False,dwell=False,dwelltime=2)
    audit=[]
    for job in plan['jobs']:
        name=job['name']
        obj=objects[name]
        # Os parametros numericos do plano e do G-code sao a referencia da rodada.
        # Nao transformar metadados em uma alteracao silenciosa da trajetoria.
        if name.startswith('ALTERNATIVA_'):
            tool=next(t for t in bank['ferramentas'] if t['id']==name[len('ALTERNATIVA_'):])
            width=bank['isolamento']['ponta_vbit']+2*abs(bank['isolamento']['cut_z'])*math.tan(math.radians(tool['angulo']/2))
            if not math.isclose(width,job['diameter_mm'],abs_tol=1e-8):
                raise ValueError('Largura mudou; regenere a geometria antes de sincronizar.')
            if job['cut_z']!=bank['isolamento']['cut_z'] or job['feed_xy']!=tool['feed_xy'] or job['feed_z']!=tool['feed_z']:
                raise ValueError('Plano diverge da biblioteca; regenere os G-codes.')
            geo=objects['isolamento_'+tool['id']]
            params=dict(shared,cutz=job['cut_z'],feedrate=tool['feed_xy'],feedrate_z=tool['feed_z'],
                        ppname_g=common['postprocessor'],vtipdia=bank['isolamento']['ponta_vbit'],vtipangle=tool['angulo'])
            geo['options'].update(params,cnctooldia=str(width))
            for entry in geo['tools'].values():
                entry.update(tooldia=width,tool_type='V',type='Iso',offset='Path',offset_value=0.0)
                entry['data'].update(params)
            audit.append(dict(name=geo['options']['name'],tool_type='V',type='Iso',diameter=width,parameters=params))
        elif not job.get('asynchronous'):
            geo_name='contorno_Edge_Cuts_cutout' if name=='contorno_endmill_20' else 'furos_22_endmill_16'
            geo=objects[geo_name]
            params=dict(shared,cutz=job['cut_z'],feedrate=job['feed_xy'],feedrate_z=job['feed_z'],
                        ppname_g=common['postprocessor'],multidepth=True,depthperpass=0.3)
            geo['options'].update(params,cnctooldia=str(job['diameter_mm']))
            for entry in geo['tools'].values():
                entry.update(tooldia=job['diameter_mm'],tool_type='C1')
                entry['data'].update(params)
        # O projeto entregue tambem deve exportar os mesmos programas adaptados.
        # gcode_parsed conserva o mesmo percurso de corte; inicio e duplicacao sao
        # adaptacoes registradas em transformacoes.json, nao nova simulacao.
        program=(codes/(name+'.nc')).read_text(encoding='utf-8')
        obj['gcode']=program
        obj['tooldia']=job['diameter_mm']
        obj['options']['tooldia']=job['diameter_mm']
        obj['feedrate']=job.get('feed_xy',job['feed_z'])
        obj['z_feedrate']=job['feed_z']
        obj['z_cut']=job['cut_z']
        obj['z_move']=common['travel_z']
        obj['spindlespeed']=common['spindle']
        if job.get('asynchronous'):
            obj['dwell']=True
            obj['dwelltime']=2
    drill=objects['furos_PTH']
    drill_params=dict(shared,drillz=-2.1,feedrate=60,ppname_e=common['postprocessor'],dwell=True,dwelltime=2)
    drill['options'].update(drill_params)
    for entry in drill['tools'].values():
        # Esta versao armazena os parametros de furacao no objeto Excellon.
        # Nao adicionar campos de tool data de outras versoes do FlatCAM.
        if 'data' in entry:
            entry['data'].update(drill_params)
    audit.append(dict(name='furos_PTH',parameters=drill_params))
    output.mkdir(parents=True,exist_ok=False)
    shutil.copytree(codes,output/'gcodes-corrigidos')
    result=output/'indicator-demo-TTC450-parametros.FlatPrj'
    result.write_bytes(lzma.compress(json.dumps(data,ensure_ascii=False).encode('utf-8')))
    reread=json.loads(lzma.decompress(result.read_bytes()))
    assert reread==data
    hashes={p.name:digest(p) for p in (output/'gcodes-corrigidos').glob('*.nc')}
    assert len(hashes)==8
    assert all(digest(codes/name)==value for name,value in hashes.items())
    report=dict(source_project_sha256=digest(project),output_project_sha256=digest(result),
                source_codes=str(codes),code_sha256=hashes,editable_parameters=audit,
                paths_regenerated=False,gcode_bytes_preserved=True,physical_execution=False,
                parsed_geometry_note='Geometria de preview herdada; nao e nova simulacao do inicio adaptado.')
    (output/'sincronizacao-parametros.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print(result)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('project','codes','config','output'):
        parser.add_argument('--'+name,required=True)
    args=parser.parse_args()
    synchronize(args.project,args.codes,args.config,args.output)
