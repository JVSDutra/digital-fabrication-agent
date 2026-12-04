"""Prepara Tcl FlatCAM da demo a partir da biblioteca da oficina. Nao opera maquina.

O script de exportacao e uma segunda etapa, depois que os jobs assincronos existem.
Os comandos cncjob nao sincronizam os campos editaveis do objeto de origem.
A entrega deve passar por sincronizar_parametros_cam.py apos exportacao e validacao.
"""
import argparse
import json
import lzma
import math
import re
from pathlib import Path


def brace(path):
    text=Path(path).resolve().as_posix()
    if any(c in text for c in '{}\r\n'):
        raise ValueError('Caminho nao representavel com seguranca em Tcl.')
    return '{'+text+'}'


def generate(config,project,out):
    config=Path(config).resolve(strict=True);project=Path(project).resolve(strict=True)
    out=Path(out)
    if not out.is_absolute():
        raise ValueError('Pasta absoluta nova obrigatoria.')
    out.mkdir(parents=True,exist_ok=False)
    bank=json.loads(config.read_text(encoding='utf-8'))
    common=bank['comum']; isolation=bank['isolamento']
    input_project=json.loads(lzma.decompress(project.read_bytes()))
    objects={o['options']['name']:o for o in input_project['objs']}
    assert all(n in objects for n in ['cobre_top_F_Cu','furos_PTH','furos_NPTH','contorno_Edge_Cuts'])
    jobs=[];lines=[]
    lines += ['set log [open '+brace(out/'gerar.log')+' w]',
              'proc step {name body} {global log; if {[catch {uplevel 1 $body} err opts]} {puts $log "FAIL $name: <$err> $opts"; flush $log; error $err}; puts $log "OK $name"; flush $log}',
              'if {[catch {', 'step novo {new}', 'step abrir {open_project '+brace(project)+'}',
              'step unidades {set_sys units MM}']
    settings={'geometry_spindlespeed':12000,'geometry_ppname_g':'grbl_11','geometry_travelz':2,
              'geometry_endz':15,'geometry_startz':15,'geometry_toolchange':False,
              'geometry_toolchangez':15,'geometry_vtipdia':.1,
              'excellon_spindlespeed':12000,'excellon_ppname_e':'grbl_11','excellon_travelz':2,
              'excellon_endz':15,'excellon_toolchange':False,'excellon_feedrate':60,'excellon_toolchangez':15}
    for k,v in settings.items():
        lines.append(f'step {k} {{set_sys {k} {v}}}')
    def cnc(name,geo,dia,z,xy,fz,multi=False):
        args=f'-dia {dia:.8f} -z_cut {z} -z_move 2 -feedrate {xy} -feedrate_z {fz} -spindlespeed 12000 -endz 15 -startz 15 -toolchange 0 -pp grbl_11'
        args+= ' -multidepth True -depthperpass 0.3' if multi else ''
        lines.append(f'step {name} {{cncjob {geo} {args} -outname {name}}}')
        lines.append('step export_'+name+' {write_gcode '+name+' '+brace(out/(name+'.nc'))+'}')
        jobs.append({'name':name,'diameter_mm':dia,'cut_z':z,'feed_xy':xy,'feed_z':fz,'multidepth':multi})
    for tool in bank['ferramentas'][:3]:
        dia=isolation['ponta_vbit']+2*abs(isolation['cut_z'])*math.tan(math.radians(tool['angulo']/2))
        geo='isolamento_'+tool['id']
        lines.append(f'step {geo} {{isolate cobre_top_F_Cu -dia {dia:.8f} -passes 1 -overlap 0 -combine 1 -outname {geo}}}')
        cnc('ALTERNATIVA_'+tool['id'],geo,dia,-.2,tool['feed_xy'],tool['feed_z'])
    # Centro da aresta real, descontando metade da espessura de plotagem (0,05 mm).
    # Quatro pontes propostas de 2 mm. Z -2,1 e passo 0,3 sao escolhas do ensaio.
    lines.append('step contorno_geo {cutout contorno_Edge_Cuts -dia 2 -margin -0.025 -gaps 4 -gapsize 2}')
    cnc('contorno_endmill_20','contorno_Edge_Cuts_cutout',2,-2.1,150,90,True)
    # milldrills desta instalacao passa use_threads a uma funcao que espera use_thread.
    # Contorno circular equivalente: centros do Excellon importado, raio (2,2-1,6)/2.
    lines.append('step geometria_furos {new_geometry furos_22_endmill_16}')
    npth=objects['furos_NPTH']
    for index,drill in enumerate(npth['drills']):
        diameter=npth['tools'][drill['tool']]['C']
        if abs(diameter-2.2)>.00001:
            raise ValueError('NPTH fora do diametro previsto nesta demonstracao.')
        match=re.fullmatch(r'POINT\s*\(([-+.\dEe]+)\s+([-+.\dEe]+)\)',drill['point']['__inst__'])
        if not match:raise ValueError('Centro Excellon invalido.')
        x,y=map(float,match.groups())
        lines.append(f'step circulo_{index} {{add_circle furos_22_endmill_16 {x:.8f} {y:.8f} 0.3}}')
    cnc('furos_22_endmill_16_cnc','furos_22_endmill_16',1.6,-2.1,150,90,True)
    for dia in (.8,.9,1.0):
        name='furacao_'+str(dia).replace('.','_')
        lines.append(f'step {name} {{drillcncjob furos_PTH -drilled_dias {dia} -diatol 0 -drillz -2.1 -travelz 2 -feedrate 60 -spindlespeed 12000 -endz 15 -toolchangez 15 -dwell False -dwelltime 0 -pp grbl_11 -opt_type T -outname {name}}}')
        jobs.append({'name':name,'diameter_mm':dia,'cut_z':-2.1,'feed_z':60,'asynchronous':True})
    lines+=['} err opts]} {puts $log "FATAL <$err> $opts"} else {puts $log READY_FOR_EXPORT}', 'flush $log','close $log']
    (out/'gerar.tcl').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    export=['set log [open '+brace(out/'exportar.log')+' w]']
    for job in jobs:
        if job.get('asynchronous'):
            n=job['name'];export += ['if {[lsearch -exact [split [get_names] "\n"] '+n+'] < 0} {error "Job '+n+' ainda nao existe; espere a conclusao e nao repita a geracao"}', 'puts $log "PRESENTE '+n+'"']
    export+=['save_project '+brace(out/'indicator-demo-TTC450.FlatPrj'), 'puts $log DONE','close $log']
    (out/'exportar.tcl').write_text('\n'.join(export)+'\n',encoding='utf-8')
    report={'config_source':config.name,'project_source':project.name,'jobs':jobs,
            'editable_parameters_require_sync':'examples/cam/sincronizar_parametros_cam.py apos validar os G-codes; nao entregar o projeto intermediario como parametrizado',
            'user_parameters':bank,'engineering_choices_not_from_user':{'through_depth':-2.1,'depth_per_pass':.3,'outline_tabs':{'count':4,'width':2},'geometry_start_z':15,'drill_start_z':2},
            'physical_execution':False,'approved_for_machine':False,
            'note':'Arquivos ALTERNATIVA sao mutuamente alternativos, nao uma sequencia de tres isolamentos.'}
    (out/'plano-cam.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print(out/'gerar.tcl')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--config',required=True);p.add_argument('--project',required=True);p.add_argument('--output',required=True)
    a=p.parse_args();generate(a.config,a.project,a.output)
