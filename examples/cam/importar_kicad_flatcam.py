"""Escreve o Tcl que importa no FlatCAM 8.991 os Gerbers e Excellon do KiCad, com nomes claros.

Uso: python importar_kicad_flatcam.py --pcb <pasta com gerbers/ e drills/ do kicad-cli> --output <pasta-nova-absoluta>
Depois: "C:/Program Files/FlatCAM/FlatCAM.exe" --headless=1 --shellfile=<output>/importar.tcl
e espere DONE em importar.log (o processo não fecha sozinho nesta versão).
Leva o canto inferior esquerdo do contorno à origem e salva indicator-demo.FlatPrj,
que é a entrada de gerar_cam_ttc450.py. Não gera trajetórias nem opera máquina.
"""
import argparse
from pathlib import Path
from gerar_cam_ttc450 import brace

LAYERS = [('gerber', 'gerbers', '*-F_Cu.*', 'cobre_top_F_Cu'), ('gerber', 'gerbers', '*-B_Cu.*', 'cobre_bottom_B_Cu'),
          ('gerber', 'gerbers', '*-Edge_Cuts.*', 'contorno_Edge_Cuts'), ('gerber', 'gerbers', '*-F_Mask.*', 'mascara_top_F_Mask'),
          ('gerber', 'gerbers', '*-B_Mask.*', 'mascara_bottom_B_Mask'), ('gerber', 'gerbers', '*-F_Silkscreen.*', 'serigrafia_top_F_Silk'),
          ('excellon', 'drills', '*-PTH.drl', 'furos_PTH'), ('excellon', 'drills', '*-NPTH.drl', 'furos_NPTH')]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--pcb', required=True); p.add_argument('--output', required=True)
    a = p.parse_args()
    pcb, out = Path(a.pcb).resolve(strict=True), Path(a.output)
    if not out.is_absolute():
        raise SystemExit('A pasta nova precisa ser absoluta.')
    out.mkdir(parents=True, exist_ok=False)
    lines = ['set log [open ' + brace(out / 'importar.log') + ' w]',
             'proc step {name body} { global log; if {[catch {uplevel 1 $body} err]} { puts $log "FAIL $name: <$err>"; flush $log; error $err } else { puts $log "OK $name"; flush $log } }',
             'catch {', 'step new {new}', 'step units {set_sys units MM}']
    for kind, folder, pattern, name in LAYERS:
        found = sorted((pcb / folder).glob(pattern))
        assert len(found) == 1, (pattern, found)
        lines.append(f'step {name} {{open_{kind} {brace(found[0])} -outname {name}}}')
    lines += ['step origem {set b [lindex [bounds contorno_Edge_Cuts] 0]; set dx [expr {-[lindex $b 0]}]; set dy [expr {-[lindex $b 1]}]; puts $log "contorno: $b offset: $dx $dy"}',
              'step offset {foreach o [split [get_names] "\\n"] { if {$o ne ""} { offset $o $dx $dy } }}',
              'step conferir {foreach o [split [get_names] "\\n"] { if {$o ne ""} { puts $log "$o: [lindex [bounds $o] 0]" } }}',
              'step salvar {save_project ' + brace(out / 'indicator-demo.FlatPrj') + '}', '}', 'puts $log DONE', 'close $log']
    (out / 'importar.tcl').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print(out / 'importar.tcl')


if __name__ == '__main__':
    main()
