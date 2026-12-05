"""PCB didatica de LED + resistor, usando o Python distribuido com KiCad 10.

Gera arquivos novos, sem editar uma sessao do PCB Editor. Nao aciona CNC.
"""
import argparse
import json
from pathlib import Path
import re
import uuid
import pcbnew


def uid():
    return str(uuid.uuid4())


def parse(text):
    tokens=iter(re.findall(r'"(?:\\.|[^"\\])*"|[()]|[^\s()]+',text))
    def node(first):
        if first!='(':
            return first
        result=[]
        for token in tokens:
            if token==')':
                return result
            result.append(node(token))
        raise ValueError('S-expression incompleta')
    return node(next(tokens))


def dump(value):
    return '('+' '.join(map(dump,value))+')' if isinstance(value,list) else value


def children(node,name):
    return [x for x in node if isinstance(x,list) and x and x[0]==name]


def all_nodes(node,name):
    if not isinstance(node,list):
        return
    if node and node[0]==name:
        yield node
    for item in node:
        yield from all_nodes(item,name)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--libraries',required=True,help='Diretorio share/kicad')
    p.add_argument('--output',required=True)
    a=p.parse_args()
    root=Path(a.libraries).resolve(strict=True)
    out=Path(a.output)
    if not out.is_absolute():
        raise ValueError('Pasta absoluta nova obrigatoria')
    out.mkdir(parents=True,exist_ok=False)
    name='indicator-demo'
    root_id=uid()
    # Placa 26 x 18 mm com origem em (100, 100); trilhas so retas ou a 45 graus (sem cantos de 90).
    ox,oy,W,H=100,100,26,18
    parts=[{'ref':'J1','lib':'Connector_Generic','symbol':'Conn_01x02','value':'5V_IN',
            'fp':'Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical',
            'sch':(76.2,76.2),'pcb':(107,107.5),'nets':{'1':'VIN','2':'GND'}},
           {'ref':'R1','lib':'Device','symbol':'R','value':'1k',
            'fp':'Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal',
            'sch':(106.68,76.2),'pcb':(110.5,104),'nets':{'1':'VIN','2':'LED_A'}},
           {'ref':'D1','lib':'Device','symbol':'LED','value':'LED_RED',
            'fp':'LED_THT:LED_D5.0mm','sch':(137.16,76.2),'pcb':(115.58,112),
            'nets':{'1':'GND','2':'LED_A'}}]
    holes=[(3,3),(W-3,3),(W-3,H-3),(3,H-3)]
    for i,position in enumerate(((ox+hx,oy+hy) for hx,hy in holes),1):
        parts.append({'ref':'H'+str(i),'lib':'Mechanical','symbol':'MountingHole','value':'M2',
                      'fp':'MountingHole:MountingHole_2.2mm_M2','sch':(50.8+i*20.32,111.76),
                      'pcb':position,'nets':{}})
    libs={}
    definitions=[]
    library_pins={}
    for part in parts:
        key=part['lib']+':'+part['symbol']
        if key in libs:
            continue
        source=root/'symbols'/(part['lib']+'.kicad_sym')
        if not source.is_file():
            source=root/'symbols'/(part['lib']+'.kicad_symdir')/(part['symbol']+'.kicad_sym')
        tree=parse(source.read_text(encoding='utf-8-sig'))
        symbol=next(s for s in children(tree,'symbol') if json.loads(s[1])==part['symbol'])
        if children(symbol,'extends'):
            raise ValueError('Este gerador requer simbolos completos, sem heranca: '+key)
        symbol[1]=json.dumps(key)
        libs[key]=symbol
        definitions.append(dump(symbol))
        pins={}
        for pin in all_nodes(symbol,'pin'):
            at=children(pin,'at')[0]
            number=json.loads(children(pin,'number')[0][1])
            pins[number]=(float(at[1]),float(at[2]),float(at[3]))
        library_pins[key]=pins
    instances=[]
    labels=[]
    for part in parts:
        part['uuid']=uid()
        x,y=part['sch']
        props=[]
        for prop,val,py,hidden in [('Reference',part['ref'],y-7,False),('Value',part['value'],y-5,False),('Footprint',part['fp'],y,True),('Datasheet','',y,True)]:
            props.append(f'(property "{prop}" {json.dumps(val)} (at {x} {py} 0) (effects (font (size 1.27 1.27))'+(' (hide yes)' if hidden else '')+'))')
        key=part['lib']+':'+part['symbol']
        pin_ids=' '.join(f'(pin "{num}" (uuid "{uid()}"))' for num in library_pins[key])
        in_bom='no' if part['ref'].startswith('H') else 'yes'
        instances.append(f'(symbol (lib_id "{key}") (at {x} {y} 0) (unit 1) (in_bom {in_bom}) (on_board yes) (dnp no) (uuid "{part["uuid"]}") '+ ' '.join(props)+pin_ids+f' (instances (project "{name}" (path "/{root_id}" (reference "{part["ref"]}") (unit 1)))))')
        for num,net in part['nets'].items():
            px,py,angle=library_pins[key][num]
            # Etiquetas diretamente no pino; KiCad determina a conectividade por coordenada.
            labels.append(f'(label "{net}" (at {x+px} {y-py} 0) (effects (font (size 1.27 1.27)) (justify left bottom)) (uuid "{uid()}"))')
    schematic=f'(kicad_sch (version 20250114) (generator "eeschema") (uuid "{root_id}") (paper "A4") (lib_symbols '+ ' '.join(definitions)+') '+' '.join(instances+labels)+')'
    (out/(name+'.kicad_sch')).write_text(schematic,encoding='utf-8')
    (out/(name+'.kicad_pro')).write_text('{}',encoding='utf-8')
    board=pcbnew.BOARD()
    board.SetFileName(str(out/(name+'.kicad_pcb')))
    nets={}
    for netname in ('VIN','GND','LED_A'):
        item=pcbnew.NETINFO_ITEM(board,'/'+netname)
        board.Add(item)
        nets[netname]=item
    coords={}
    for part in parts:
        lib,item=part['fp'].split(':')
        fp=pcbnew.FootprintLoad(str(root/'footprints'/(lib+'.pretty')),item)
        if fp is None:
            raise ValueError('Footprint nao carregado: '+part['fp'])
        fp.SetReference(part['ref'])
        fp.SetValue(part['value'])
        fp.SetFPID(pcbnew.LIB_ID(lib,item))
        fp.SetPosition(pcbnew.VECTOR2I(*(pcbnew.FromMM(v) for v in part['pcb'])))
        path=pcbnew.KIID_PATH()
        path.push_back(pcbnew.KIID(root_id))
        path.push_back(pcbnew.KIID(part['uuid']))
        fp.SetPath(path)
        fp.Value().SetVisible(False)
        if part['ref'].startswith('H'):
            fp.Reference().SetVisible(False)  # furos de fixação sem rótulo: a serigrafia fica para J1, R1, D1 e a polaridade
        board.Add(fp)
        for pad in fp.Pads():
            number=pad.GetNumber()
            if number in part['nets']:
                pad.SetNet(nets[part['nets'][number]])
                coords[(part['ref'],number)]=tuple(pcbnew.ToMM(v) for v in pad.GetPosition())
    outline=[(ox,oy),(ox+W,oy),(ox+W,oy+H),(ox,oy+H),(ox,oy)]
    def point(p):
        return pcbnew.VECTOR2I(*(pcbnew.FromMM(v) for v in p))
    for start,end in zip(outline,outline[1:]):
        edge=pcbnew.PCB_SHAPE()
        edge.SetShape(pcbnew.SHAPE_T_SEGMENT)
        edge.SetStart(point(start));edge.SetEnd(point(end))
        edge.SetLayer(pcbnew.Edge_Cuts);edge.SetWidth(pcbnew.FromMM(.05));board.Add(edge)
    j2=coords[('J1','2')];d1=coords[('D1','1')]
    paths=[('VIN',[coords[('J1','1')],coords[('R1','1')]]),  # uma diagonal a 45 graus
           ('LED_A',[coords[('R1','2')],coords[('D1','2')]]),  # reta vertical
           ('GND',[d1,(j2[0]+d1[1]-j2[1],d1[1]),j2])]  # horizontal e chanfro a 45 graus ate o J1
    for net,points in paths:
        for start,end in zip(points,points[1:]):
            dx,dy=abs(end[0]-start[0]),abs(end[1]-start[1])
            assert min(dx,dy)<1e-6 or abs(dx-dy)<1e-6,('trilha fora de 0/45/90 graus',net,start,end)
            trace=pcbnew.PCB_TRACK(board)
            trace.SetStart(point(start));trace.SetEnd(point(end))
            trace.SetLayer(pcbnew.F_Cu);trace.SetWidth(pcbnew.FromMM(.5));trace.SetNet(nets[net]);board.Add(trace)
    # Polaridade da entrada na serigrafia, ao lado dos pinos do J1: pino 1 = +5 V, pino 2 = GND.
    for sign,pad in (('+','1'),('-','2')):
        x,y=coords[('J1',pad)]
        mark=pcbnew.PCB_TEXT(board)
        mark.SetText(sign);mark.SetLayer(pcbnew.F_SilkS);mark.SetPosition(point((x-2.8,y)))
        mark.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(1.5),pcbnew.FromMM(1.5)));mark.SetTextThickness(pcbnew.FromMM(.3))
        board.Add(mark)
    pcbnew.SaveBoard(str(out/(name+'.kicad_pcb')),board)
    report={'kicad':pcbnew.GetBuildVersion(),'board_mm':[W,H,1.6],'origin_mm':[ox,oy],
            'holes_local_mm':[list(h) for h in holes],'pad_positions':{str(k):v for k,v in coords.items()},
            'circuit':'Entrada demonstrativa 5 V, resistor 1 kohm em serie com LED; sem alimentacao real.',
            'assumed_led_drop_v':2,'estimated_current_ma':3,'physical_test':False}
    (out/'design.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps(report,indent=2))


if __name__=='__main__':
    main()
