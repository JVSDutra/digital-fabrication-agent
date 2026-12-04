"""Cupom parametrico pelo CAD nativo do Orca; ensaiar em perfil exclusivo.

Nao envia impressao. Requer MCP/Design no binario efetivamente executado.
"""
import argparse
import json
import math
from pathlib import Path

from orca_mcp_client import OrcaClient, OrcaError


def run(profile, output):
    output = Path(output)
    if not output.is_absolute():
        raise OrcaError('Use uma pasta absoluta nova para as evidencias.')
    output.mkdir(parents=True, exist_ok=False)
    client = OrcaClient(profile, output / 'commands.jsonl')

    def call(tool, **arguments):
        result = client.call(tool, arguments)
        while isinstance(result, dict) and result.get('status') == 'running' and result.get('job') is not None:
            result = client.call('app_wait', {'for': 'job', 'job': result['job'], 'timeout_s': 45})
        if isinstance(result, dict) and (result.get('ok') is False or result.get('status') == 'blocked_by_dialog'):
            raise OrcaError('Operacao nao concluida; consultar journal e estado, sem repetir mutacao.')
        return result

    state = call('app_state')
    (output / 'initial-state.json').write_text(json.dumps(state, indent=2), encoding='utf-8')
    # Este runner somente aceita uma sessao separada e vazia, conferida pelo operador.
    # Nao descarta nem fecha documentos para liberar a sessao.
    design = call('design_describe')
    if design.get('bodies') or design.get('features'):
        raise OrcaError('O Design deve estar vazio; abra um projeto exclusivo sem descartar trabalho.')
    call('solid_extrude', width=60, height=24, distance=3, operation='new_body')
    holes = []
    for x, diameter in zip((-18, 0, 18), (6.2, 6.4, 6.6)):
        holes.append(call('solid_hole', body=0, diameter=diameter, through=True, x=x, y=0, plane='XY'))
    for x in (-18, 0, 18):
        call('sketch_create', plane='XY')
        call('sketch_draw', type='circle_center', center=[x, 22], radius=3)
        sketch = call('sketch_finish')
        call('solid_extrude', sketch=sketch['sketch_index'], distance=8, operation='new_body')
    expected = 60 * 24 * 3 - math.pi / 4 * sum(d*d for d in (6.2, 6.4, 6.6)) * 3
    mass = call('body_mass_properties', body=0)
    # Comparar a chave/unidade real retornada antes de liberar o teste numerico.
    report = {'units': 'mm', 'plate_mm': [60, 24, 3], 'pin_diameter_mm': 6,
              'diametral_clearances_mm': [0.2, 0.4, 0.6], 'expected_plate_volume_mm3': expected,
              'native_plate_mass_properties': mass, 'holes': holes,
              'status': 'modelagem executada; validacao e fatiamento pendentes'}
    (output / 'geometry.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    call('design_export_step', path=str(output / 'coupon.step'), overwrite=False)
    call('design_commit_to_plate', mode='bodies')
    call('project_save', path=str(output / 'coupon.3mf'), overwrite=False)
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--profile', required=True)
    parser.add_argument('--output', required=True)
    args = parser.parse_args()
    print(json.dumps(run(args.profile, args.output), indent=2))
