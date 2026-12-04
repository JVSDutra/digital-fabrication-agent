"""Conclui o cupom criado por orca_coupon.py na mesma sessao exclusiva."""
import argparse
import json
import math
from pathlib import Path
from orca_mcp_client import OrcaClient, OrcaError


def complete(profile, output):
    output = Path(output).resolve(strict=True)
    client = OrcaClient(profile, output / 'commands.jsonl')

    def call(tool, **args):
        result = client.call(tool, args)
        while result.get('status') == 'running' and result.get('job') is not None:
            result = client.call('app_wait', {'for': 'job', 'job': result['job'], 'timeout_s': 45})
        if result.get('ok') is False or result.get('status') == 'blocked_by_dialog':
            raise OrcaError(str(result))
        return result

    design = call('design_describe')
    if len(design['features']) != 11 or len(design['bodies']) != 4:
        raise OrcaError('Este passo requer o cupom inicial com 11 features e 4 corpos.')
    expected = 60*24*3 - math.pi/4 * sum(d*d for d in (6.2,6.4,6.6))*3
    mass = call('body_mass_properties', body=0)
    assert mass['valid'] and mass['is_solid'] and abs(mass['volume']-expected)<.001
    call('view_set', tab='design', camera='iso', projection='orthographic')
    call('view_set', camera='fit_objects')
    call('window_screenshot', target='canvas', save_path=str(output/'01-cad-original.png'), include_image=False)
    edit = call('feature_edit', feature=1, fields={'distance':4})
    edited = call('body_mass_properties', body=0)
    assert abs(edited['volume']-expected*4/3)<.001
    call('window_screenshot', target='canvas', save_path=str(output/'02-cad-editado-4mm.png'), include_image=False)
    call('feature_edit', feature=1, fields={'distance':3})
    restored = call('body_mass_properties', body=0)
    assert abs(restored['volume']-expected)<.001
    # Marcas 1/2/3 identificam as folgas diametrais esquerda->direita.
    plane = call('construct_plane', type='offset', base='XY', offset=2.4)
    datum = plane.get('plane_index', plane.get('datum_index', plane.get('index')))
    if datum is None:
        raise OrcaError('Conferir o indice retornado pelo plano; nenhuma mutacao foi repetida.')
    for count, x in enumerate((-18,0,18), 1):
        for marker in range(count):
            cx=x+(marker-(count-1)/2)*2
            profile=[[cx-.4,8],[cx+.4,8],[cx+.4,10],[cx-.4,10]]
            call('solid_extrude', profile=profile, distance=.6, plane={'datum':datum}, operation='cut', body=0)
    final = call('body_mass_properties', body=0)
    assert abs(final['volume']-(expected-5.76))<.001
    # Substitui somente os quatro objetos que este runner criou nesta sessao exclusiva.
    call('design_commit_to_plate', mode='bodies', replace=[0,1,2,3])
    call('object_arrange', plates='current', rotate=False, spacing=5)
    call('project_export', format='stl', path=str(output/'coupon-final.stl'), overwrite=False)
    call('project_save', path=str(output/'coupon-final.3mf'), overwrite=False)
    call('plate_slice', plates='current', preview=True)
    stats = call('plate_slice_stats', plate=0)
    call('view_set', tab='preview', camera='iso', view_type='feature_type')
    call('view_set', camera='fit_objects')
    call('window_screenshot', target='canvas', save_path=str(output/'03-fatiamento.png'), include_image=False)
    call('project_export', format='gcode', path=str(output/'coupon.gcode'), overwrite=False)
    call('project_export', format='sliced_3mf', path=str(output/'coupon-sliced.3mf'), overwrite=False)
    report={'edit':edit,'volume_original':mass,'volume_edited':edited,'volume_restored':restored,
            'volume_marked':final,'slice_stats':stats,'physical_print':False}
    (output/'validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    return report


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--profile',required=True)
    parser.add_argument('--output',required=True)
    args=parser.parse_args()
    print(json.dumps(complete(args.profile,args.output),indent=2))
