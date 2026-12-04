"""Integra o STEP da PCB didatica a caixa e tampa parametrizadas no Orca CAD."""
import argparse
import json
from pathlib import Path
from orca_mcp_client import OrcaClient, OrcaError


def run(profile, step, output, resume_import=False):
    step=Path(step).resolve(strict=True)
    output=Path(output)
    if not output.is_absolute():
        raise OrcaError('Pasta absoluta nova obrigatoria.')
    output.mkdir(parents=True,exist_ok=False)
    c=OrcaClient(profile,output/'commands.jsonl')
    def call(tool,**args):
        v=c.call(tool,args)
        while v.get('status')=='running' and 'job' in v:
            v=c.call('app_wait',{'for':'job','job':v['job'],'timeout_s':45})
        if v.get('ok') is False or v.get('error') or v.get('status')=='blocked_by_dialog':
            raise OrcaError(str(v))
        return v
    def plane(z):
        v=call('construct_plane',type='offset',base='XY',offset=z)
        return {'datum':v.get('plane_index',v.get('datum_index',v.get('index')))}
    def box(x0,x1,y0,y1,z,h,operation='new_body',body=-1):
        return call('solid_extrude',profile=[[x0,y0],[x1,y0],[x1,y1],[x0,y1]],
                    plane='XY' if z==0 else plane(z),distance=h,operation=operation,body=body)
    def cylinder(x,y,z,r,h,body):
        call('sketch_create',plane=plane(z))
        call('sketch_draw',type='circle_center',center=[x,y],radius=r)
        sk=call('sketch_finish')
        return call('solid_extrude',sketch=sk['sketch_index'],distance=h,operation='join',body=body)
    def shot(name):
        call('view_set',tab='design',camera='iso',projection='orthographic')
        call('view_set',camera='fit_objects')
        call('window_screenshot',target='canvas',save_path=str(output/name),include_image=False)
    if not resume_import:
        if call('app_state')['project']['dirty']:
            raise OrcaError('Salve o projeto anterior. Nenhum descarte automatico.')
        call('project_new',discard_changes=False,silent=True)
        call('view_set',tab='design')
        call('design_import_step',path=str(step))
    imported=call('design_describe')
    assert len(imported['bodies'])==4 and all(f['type']=='Import' for f in imported['features'])
    pcb=next(b for b in imported['bodies'] if abs(b['bbox']['max'][0]-b['bbox']['min'][0]-30)<.01)
    pcb_index=pcb['index']
    assert pcb_index==3 and abs(pcb['bbox']['max'][1]-pcb['bbox']['min'][1]-24)<.01
    origin=imported['modeling_origin']
    for i in range(4):
        call('body_transform',body=i,dx=origin[0]-15,dy=origin[1]-12,dz=6.5)
        call('body_set',body=i,name=['Conector J1','LED D1','Resistor R1','PCB'][i],
             color=['#34445B','#DB413C','#CDA665','#2B8152'][i])
    # Base 36 x 30, cavidade 32 x 26: folga lateral nominal 1 mm por lado da PCB.
    box(-18,18,-15,15,0,20.5)
    base=4
    box(-16,16,-13,13,2.5,18,'cut',base)
    holes=[(-12,-9),(12,-9),(12,9),(-12,9)]
    for x,y in holes:
        cylinder(x,y,2.5,2.4,4,base)
    pilot_plane=plane(2)
    for x,y in holes:
        call('solid_hole',body=base,plane=pilot_plane,x=x,y=y,diameter=1.7,depth=4.5)
    box(-18,18,-15,15,20.5,2)
    lid=5
    for x,y in holes:
        cylinder(x,y,8.3,2.4,12.2,lid)
        call('solid_hole',body=lid,plane='XY',x=x,y=y,diameter=2.4,through=True)
    call('solid_hole',body=lid,plane='XY',x=3.47,y=-2,diameter=6.4,through=True)
    box(-10,-6,1,7,20.5,2,'cut',lid)
    call('body_set',body=base,name='Caixa',color='#287D88')
    call('body_set',body=lid,name='Tampa',color='#E7A947')
    model=call('design_describe')
    masses={str(i):call('body_mass_properties',body=i) for i in (base,lid,pcb_index)}
    assert all(m['valid'] and m['volume']>0 for m in masses.values())
    good=call('design_interference',min_volume=.001)
    enclosure_collisions=[p for p in good['interferences'] if p['body_a'] in (base,lid) or p['body_b'] in (base,lid)]
    assert not enclosure_collisions
    shot('01-caixa-fechada.png')
    call('body_set',body=lid,visible=False)
    shot('02-pcb-na-caixa.png')
    call('body_transform',body=pcb_index,dx=2)
    counter=call('design_interference',min_volume=.001)
    assert any(p['body_a']==base or p['body_b']==base for p in counter['interferences'])
    shot('03-contraprova-pcb-deslocada.png')
    call('body_transform',body=pcb_index,dx=-2)
    call('body_set',body=lid,visible=True)
    call('design_export_step',path=str(output/'assembly.step'),overwrite=False)
    call('project_save',path=str(output/'assembly.3mf'),overwrite=False)
    for i in range(4):
        call('body_set',body=i,visible=False)
    # Virar a tampa: exterior plano na mesa, pilares para cima.
    call('body_transform',body=lid,angle=180,axis_x=1,axis_y=0,axis_z=0,
         pivot_x=origin[0],pivot_y=origin[1],pivot_z=21.5)
    call('body_transform',body=lid,dy=45,dz=-20.5)
    call('design_commit_to_plate',mode='bodies')
    call('object_arrange',plates='current',rotate=False,spacing=8)
    call('project_export',format='stl',path=str(output/'print-layout.stl'),overwrite=False)
    call('project_save',path=str(output/'print-layout.3mf'),overwrite=False)
    call('plate_slice',plates='current',preview=True)
    stats=call('plate_slice_stats',plate=0)
    call('view_set',tab='preview',camera='iso',zoom=6,legend_collapsed=True,gcode_window=False)
    call('window_screenshot',target='canvas',save_path=str(output/'04-fatiamento.png'),include_image=False)
    call('project_export',format='gcode',path=str(output/'enclosure.gcode'),overwrite=False)
    call('project_export',format='sliced_3mf',path=str(output/'enclosure-sliced.3mf'),overwrite=False)
    report={'pcb_source':step.name,'pcb_body_bbox_exported':pcb['bbox'],
            'enclosure_mm':[36,30,22.5],'pcb_bottom_z_mm':6.5,'side_clearance_mm':1,
            'lid_to_led_clearance_mm':20.5-(6.5+imported['bodies'][1]['bbox']['max'][2]),
            'interference':good,'enclosure_collisions':enclosure_collisions,'counterproof':counter,
            'mass_properties':masses,'slice_stats':stats,'physical_test':False,
            'limitations':['Modelo demonstrativo; parafusos, cabos e tolerancias fisicas nao homologados.',
                           'STEP de referencia conserva espessura exportada; nao equiparar a espessura nominal da placa.']}
    (output/'validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    return report


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--profile',required=True);p.add_argument('--step',required=True)
    p.add_argument('--output',required=True);p.add_argument('--resume-import',action='store_true')
    a=p.parse_args()
    print(json.dumps(run(a.profile,a.step,a.output,a.resume_import),indent=2))
