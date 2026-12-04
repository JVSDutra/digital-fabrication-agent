"""Exporta jobs FlatCAM, normaliza dwell e opcionalmente corrige ciclos de furacao.

Sem --corrigir-furacao, muda somente G4. Com a flag, remove o ciclo consecutivo duplicado
e estabelece Z15 antes do primeiro XY, preservando centros, profundidade e avancos.
Nao opera maquina. Pausa de 2 s e uma proposta para avaliacao do operador.
"""
import argparse
import hashlib
import json
import lzma
from pathlib import Path
import re


def sha(data):return hashlib.sha256(data).hexdigest()


def correct_drill_cycles(text):
    pattern=r'G00 X[-+.\d]+ Y[-+.\d]+\nG01 Z-2\.1000\nG01 Z0\nG00 Z2\.0000\n'
    cycles=list(re.finditer(pattern,text))
    if len(cycles)!=3 or cycles[0].group()!=cycles[1].group() or cycles[1].group()==cycles[2].group():
        raise ValueError('A furacao nao corresponde ao caso auditado de tres ciclos, primeiro duplicado.')
    before_centers={m.group().splitlines()[0] for m in cycles}
    text=text[:cycles[0].start()]+text[cycles[0].end():]
    if text.count('G00 Z2.0000\n')<3 or text.index('G00 Z2.0000')>text.index('M03 S12000'):
        raise ValueError('Inicio legado nao corresponde ao caso auditado.')
    text=text.replace('G00 Z2.0000\n','G00 Z15.0000\n',1)
    first_cycle=re.search(pattern,text)
    start,end=first_cycle.span()
    block=first_cycle.group().replace('\nG01 Z-2.1000','\nG00 Z2.0000\nG01 Z-2.1000',1)
    text=text[:start]+block+text[end:]
    text=text.replace('(Z Start: None mm)','(Z Start: 15.0 mm)',1)
    # O ciclo inicial ganhou um travel antes do mergulho. Os centros continuam identicos.
    after_centers=set(re.findall(r'(?m)^G00 X[-+.\d]+ Y[-+.\d]+$',text))
    if before_centers!=after_centers or len(re.findall(r'(?m)^G01 Z-2\.1000$',text))!=2:
        raise ValueError('Centros ou numero de mergulhos inesperados apos a correcao.')
    return text


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--folder',required=True)
    p.add_argument('--output-name',default='gcodes-revisao')
    p.add_argument('--corrigir-furacao',action='store_true')
    a=p.parse_args();folder=Path(a.folder).resolve(strict=True)
    project=folder/'indicator-demo-TTC450-final.FlatPrj'
    if not project.exists():project=folder/'indicator-demo-TTC450.FlatPrj'
    data=json.loads(lzma.decompress(project.read_bytes()))
    jobs={o['options']['name']:o for o in data['objs'] if o['kind']=='cncjob'}
    plan=json.loads((folder/'plano-cam.json').read_text(encoding='utf-8'))
    if Path(a.output_name).name!=a.output_name:raise ValueError('Nome de pasta invalido')
    out=folder/a.output_name;out.mkdir(exist_ok=False)
    raw=out/'originais-furacao';raw.mkdir()
    transformations=[]
    for job in plan['jobs']:
        name=job['name']
        if job.get('asynchronous'):
            source_name=name if name in jobs else name.replace('furacao_','furacao_final_')
            text=jobs[source_name]['gcode']
            original=text.encode('utf-8')
            (raw/(name+'.nc')).write_bytes(original)
            replacement,count=re.subn(r'(?m)^G4 P1000\s*$', 'G4 P2',text)
            if count!=1:raise ValueError('Dwell legado nao corresponde ao caso auditado: '+name)
            before=[line for line in text.splitlines() if not line.startswith('G4 ')]
            after=[line for line in replacement.splitlines() if not line.startswith('G4 ')]
            if before!=after:raise ValueError('A normalizacao mudou outras linhas.')
            changes=['G4 P1000 -> G4 P2']
            if a.corrigir_furacao:
                replacement=correct_drill_cycles(replacement)
                changes+=['remocao do primeiro ciclo consecutivo duplicado; centros preservados',
                          'primeiro Z para 15 mm; travel Z2 antes do primeiro mergulho; cabecalho Z Start atualizado']
            target=replacement.encode('utf-8')
            (out/(name+'.nc')).write_bytes(target)
            transformations.append({'file':name+'.nc','source_job':source_name,'source_sha256':sha(original),
                                    'output_sha256':sha(target),'changes':changes,
                                    'proposed_dwell_seconds':2,'operator_approval':False})
        else:
            (out/(name+'.nc')).write_bytes((folder/(name+'.nc')).read_bytes())
    plan['engineering_choices_not_from_user']['drill_dwell_seconds']=2
    if a.corrigir_furacao:plan['engineering_choices_not_from_user']['drill_start_z']=15
    (out/'plano-cam.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2),encoding='utf-8')
    (out/'transformacoes.json').write_text(json.dumps({'native_project_sha256':sha(project.read_bytes()),'changes':transformations},indent=2),encoding='utf-8')
    print(out)


if __name__=='__main__':main()
