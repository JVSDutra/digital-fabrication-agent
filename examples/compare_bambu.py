"""Fatia uma copia 3MF no Bambu Studio; nenhuma operacao de impressora."""
import argparse
import json
from pathlib import Path
import subprocess


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--executable',required=True)
    parser.add_argument('--input',required=True)
    parser.add_argument('--output',required=True)
    args=parser.parse_args()
    executable=Path(args.executable).resolve(strict=True)
    source=Path(args.input).resolve(strict=True)
    output=Path(args.output)
    if not output.is_absolute():
        raise ValueError('Saida deve ser absoluta e nova.')
    output.mkdir(parents=True,exist_ok=False)
    command=[str(executable),'--allow-newer-file','--slice','0',
             '--export-3mf','comparison.3mf','--outputdir',str(output),str(source)]
    result=subprocess.run(command,cwd=executable.parent,capture_output=True,timeout=180)
    (output/'stdout.log').write_bytes(result.stdout)
    (output/'stderr.log').write_bytes(result.stderr)
    report={'command':command,'exit_code':result.returncode,'physical_print':False,
            'output_exists':(output/'comparison.3mf').is_file(),
            'limitation':'Importa configuracao do 3MF Orca; nao e comparacao de perfis identicos homologados.'}
    (output/'result.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps(report,indent=2))
    if result.returncode or not report['output_exists']:
        raise RuntimeError('Fatiamento Bambu nao concluido; conferir logs preservados.')


if __name__=='__main__':
    main()
