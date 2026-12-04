"""Suporte articulado generico: geometria, duas poses e contraprova no CAD do Orca.

Usa uma sessao exclusiva cujo projeto anterior ja esteja salvo. Nao imprime.
"""
import argparse
import json
import math
from pathlib import Path
from orca_mcp_client import OrcaClient, OrcaError


def run(profile, output):
    output=Path(output)
    if not output.is_absolute():
        raise OrcaError('Pasta de saida deve ser absoluta e nova.')
    output.mkdir(parents=True,exist_ok=False)
    c=OrcaClient(profile,output/'commands.jsonl')

    def call(tool,**args):
        value=c.call(tool,args)
        while value.get('status')=='running' and 'job' in value:
            value=c.call('app_wait',{'for':'job','job':value['job'],'timeout_s':45})
        if value.get('ok') is False or value.get('status')=='blocked_by_dialog':
            raise OrcaError(str(value))
        return value

    def datum(base,offset):
        v=call('construct_plane',type='offset',base=base,offset=offset)
        return {'datum':v.get('plane_index',v.get('datum_index',v.get('index')))}

    def box(x0,x1,y0,y1,z,height,operation='new_body',body=-1):
        plane='XY' if z==0 else datum('XY',z)
        return call('solid_extrude',profile=[[x0,y0],[x1,y0],[x1,y1],[x0,y1]],
                    plane=plane,distance=height,operation=operation,body=body)

    def snapshot(name):
        call('view_set',tab='design',camera='iso',projection='orthographic')
        call('view_set',camera='fit_objects')
        return call('window_screenshot',target='canvas',save_path=str(output/name),include_image=False)

    if call('app_state')['project']['dirty']:
        raise OrcaError('Salve o projeto anterior; este runner nao descarta alteracoes.')
    call('project_new',discard_changes=False,preset_changes='keep',silent=True)
    call('view_set',tab='design')
    origin=call('design_describe')['modeling_origin']
    if call('design_describe')['bodies']:
        raise OrcaError('O novo projeto nao tem Design vazio.')
    box(-25,25,-20,20,0,4)
    for x in (-10,10):
        box(x-3,x+3,-8,8,4,20,'join',0)
    axis_plane=datum('YZ',-20)
    call('solid_hole',body=0,plane=axis_plane,x=0,y=18,diameter=6.4,through=True)
    for x in (-19,19):
        for y in (-13,13):
            call('solid_hole',body=0,plane='XY',x=x,y=y,diameter=3.4,through=True)
    box(-6,6,-5,38,13,10)
    call('solid_hole',body=1,plane=axis_plane,x=0,y=18,diameter=6.4,through=True)
    for x in (-3,3):
        call('solid_hole',body=1,plane='XY',x=x,y=30,diameter=2.4,through=True)
    pin_plane=datum('YZ',-15)
    call('sketch_create',plane=pin_plane)
    call('sketch_draw',type='circle_center',center=[0,18],radius=3)
    sk=call('sketch_finish')
    call('solid_extrude',sketch=sk['sketch_index'],distance=30,operation='new_body')
    for i,name,color in [(0,'Base bifurcada','#287D88'),(1,'Braco sensor','#E7A947'),(2,'Pino demonstrativo','#7183AA')]:
        call('body_set',body=i,name=name,color=color)
    masses=[call('body_mass_properties',body=i) for i in range(3)]
    assert all(m['valid'] and m['is_solid'] for m in masses)
    expected_base=50*40*4+2*6*16*20-math.pi*3.2**2*12-4*math.pi*1.7**2*4
    expected_arm=12*43*10-math.pi*3.2**2*12-2*math.pi*1.2**2*10
    assert abs(masses[0]['volume']-expected_base)<.001
    assert abs(masses[1]['volume']-expected_arm)<.001
    assert abs(masses[2]['volume']-math.pi*9*30)<.001
    pose0=call('design_interference',min_volume=.001)
    assert pose0['count']==0
    snapshot('01-montagem-0graus.png')
    pivot={'pivot_x':origin[0],'pivot_y':origin[1],'pivot_z':18,
           'axis_x':1,'axis_y':0,'axis_z':0}
    call('body_transform',body=1,angle=45,**pivot)
    pose45=call('design_interference',min_volume=.001)
    assert pose45['count']==0
    snapshot('02-montagem-45graus.png')
    call('body_transform',body=1,angle=-45,**pivot)
    call('body_transform',body=1,dx=8)
    counter=call('design_interference',min_volume=.001)
    assert counter['count']>0
    snapshot('03-contraprova-colisao.png')
    call('body_transform',body=1,dx=-8)
    restored=call('design_interference',min_volume=.001)
    assert restored['count']==0
    call('design_export_step',path=str(output/'assembly.step'),overwrite=False)
    call('project_save',path=str(output/'assembly.3mf'),overwrite=False)
    # Layout de fabricacao e um estado posterior: conserva o STEP/3MF montado anterior.
    call('body_transform',body=1,dy=65,dz=-13)
    call('body_transform',body=2,angle=-90,axis_x=0,axis_y=1,axis_z=0,
         pivot_x=origin[0],pivot_y=origin[1],pivot_z=18)
    call('body_transform',body=2,dx=40,dz=-3)
    call('design_commit_to_plate',mode='bodies')
    call('object_arrange',plates='current',rotate=False,spacing=8)
    call('project_export',format='stl',path=str(output/'print-layout.stl'),overwrite=False)
    call('project_save',path=str(output/'print-layout.3mf'),overwrite=False)
    call('plate_slice',plates='current',preview=True)
    stats=call('plate_slice_stats',plate=0)
    call('view_set',tab='preview',legend_collapsed=True,gcode_window=False,camera='iso',zoom=5)
    call('window_screenshot',target='canvas',save_path=str(output/'04-fatiamento.png'),include_image=False)
    call('project_export',format='gcode',path=str(output/'support.gcode'),overwrite=False)
    call('project_export',format='sliced_3mf',path=str(output/'support-sliced.3mf'),overwrite=False)
    report={'units':'mm','masses':masses,'pose_0':pose0,'pose_45':pose45,'counterproof':counter,
            'restored':restored,'slice_stats':stats,'physical_print':False,
            'limitations':['Pino sem trava: demonstra articulacao, nao um produto final.',
                           'Nao houve ensaio de carga, folga ou impressao fisica.']}
    (output/'validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    return report


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--profile',required=True)
    p.add_argument('--output',required=True)
    a=p.parse_args()
    print(json.dumps(run(a.profile,a.output),indent=2))
