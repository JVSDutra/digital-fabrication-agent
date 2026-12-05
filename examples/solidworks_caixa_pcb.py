# Exemplo 3 no SolidWorks: caixa e tampa para a PCB do KiCad (STEP real importado), montagem e interferencia.
# Unidades: mm. So cria arquivos novos em OUT; nada e enviado a impressora.
# Rodar, com o SolidWorks aberto: python solidworks_caixa_pcb.py <pasta-nova-absoluta> <placa.step exportado do KiCad>
# As medidas da placa, os furos M2, o LED e o J1 vêm do design.json que make_indicator_pcb.py grava ao lado do STEP.
import math, os, sys, json, shutil
from pathlib import Path
import win32com.client, pythoncom

if not __debug__:
    raise RuntimeError('Execute sem -O: as verificações usam assert.')
if len(sys.argv) != 3 or not Path(sys.argv[1]).is_absolute():
    sys.exit("Uso: python solidworks_caixa_pcb.py <pasta-nova-absoluta> <placa.step>")
OUT = str(Path(sys.argv[1]).resolve())
os.makedirs(OUT, exist_ok=False)  # nunca sobrescreve uma rodada anterior
os.makedirs(os.path.join(OUT, 'prints'))
sw = globals().get('sw') or win32com.client.Dispatch('SldWorks.Application')
sw.Visible = True
mm = 0.001
NULL = win32com.client.VARIANT(pythoncom.VT_DISPATCH, None)
BYREF = lambda: win32com.client.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
PI = math.pi


def novo(tipo):  # 8 = peça, 9 = montagem (template padrão, qualquer idioma)
    sw.NewDocument(sw.GetUserPreferenceStringValue(tipo), 0, 0, 0)
    return sw.ActiveDoc


def plano(d, n):  # n-ésimo plano da árvore: 0 frontal (XY), 2 direita (YZ)
    f, k = d.FirstFeature, -1
    while True:
        if f.GetTypeName2 == 'RefPlane':
            k += 1
            if k == n:
                break
        f = f.GetNextFeature
    d.ClearSelection2(True)
    assert f.Select2(False, 0)


def face(d, x, y, z):  # face de topo (normal Z); a seleção por ponto segue o raio da vista atual
    d.ShowNamedView2('*Front', 1)
    d.ClearSelection2(True)
    assert d.Extension.SelectByID2('', 'FACE', x*mm, y*mm, z*mm, False, 0, NULL, 0), (x, y, z)
    d.SketchManager.InsertSketch(True)


def fecha(d):
    d.SketchManager.InsertSketch(True)
    f = d.FeatureByPositionReverse(0)
    d.ClearSelection2(True)
    f.Select2(False, 0)


def extrude(d, prof):
    return d.FeatureManager.FeatureExtrusion2(True, False, False, 0, 0, prof*mm, 0, False, False, False, False,
                                              0, 0, False, False, False, False, True, True, True, 0, 0, False)


def corte(d, dois_lados=False):  # passante; dois_lados para esboço no plano do meio
    return d.FeatureManager.FeatureCut3(not dois_lados, False, False, 1, 1, 0, 0, False, False, False, False,
                                        0.0, 0.0, False, False, False, False, False, False, False, False, False,
                                        False, 0, 0.0, False)


def nomeia(f, nome):
    assert f is not None, nome
    f.Name = nome
    return f


def cilindros(d, r):  # [(origem mm, eixo)] das faces cilíndricas de raio r
    out = []
    for f in d.GetBodies2(0, True)[0].GetFaces():
        s = f.GetSurface
        if s.IsCylinder:
            p = s.CylinderParams
            if abs(p[6] - r*mm) < 1e-7:
                out.append((tuple(round(v/mm, 3) for v in p[:3]), tuple(round(abs(v), 3) for v in p[3:6])))
    return out


def furo_em_x(d, y, z, r, nome):
    """Furo passante paralelo a X, esboçado no plano direito; o centro (0, y, z) do modelo é convertido
    para o esboço pela transformação do próprio esboço (os eixos do plano direito não são os do modelo)."""
    plano(d, 2)
    d.SketchManager.InsertSketch(True)
    m = d.SketchManager.ActiveSketch.ModelToSketchTransform.ArrayData  # linhas = imagens de X, Y, Z; depois translação
    p = (0.0, y*mm, z*mm)
    u, v = (sum(p[i]*m[3*i+j] for i in range(3)) + m[9+j] for j in range(2))
    d.SketchManager.CreateCircleByRadius(u, v, 0, r*mm)
    fecha(d)
    f = nomeia(corte(d, dois_lados=True), nome)
    assert any(abs(o[1]-y) < 1e-3 and abs(o[2]-z) < 1e-3 and a[0] == 1 for o, a in cilindros(d, r)), cilindros(d, r)
    return f


def cor(d, rgb):
    d.GetBodies2(0, True)[0].MaterialPropertyValues2 = win32com.client.VARIANT(
        pythoncom.VT_ARRAY | pythoncom.VT_R8, list(rgb) + [1, 1, 0.5, 0.4, 0, 0])


def volume(d):
    d.ForceRebuild3(False)
    return d.Extension.CreateMassProperty.Volume / mm**3


def salva_peca(d, nome, vol_esperado):
    v = volume(d)
    print('%s: volume %.2f mm3 (esperado %.2f)' % (nome, v, vol_esperado))
    assert abs(v - vol_esperado) < 0.05, (nome, v)
    d.ShowNamedView2('*Isometric', 7); d.ViewZoomtofit2()
    p = os.path.join(OUT, nome + '.SLDPRT')
    assert d.SaveAs3(p, 0, 1) == 0
    for ext in ('STEP', 'STL'):
        assert d.SaveAs3(os.path.join(OUT, nome + '.' + ext), 0, 1) == 0
    return p



SOURCE=Path(sys.argv[2]).resolve(strict=True)
design=json.loads((SOURCE.parent/'design.json').read_text(encoding='utf-8'))
W,H=design['board_mm'][:2];ox,oy=design['origin_mm']
pads={k:v for k,v in design['pad_positions'].items()}
def local(x,y):  # KiCad (mm, Y para baixo) -> caixa (centro da placa, Y para cima)
    return x-ox-W/2,-(y-oy-H/2)
HOLES=[local(ox+hx,oy+hy) for hx,hy in design['holes_local_mm']]
LED=local(*[(a+b)/2 for a,b in zip(pads["('D1', '1')"],pads["('D1', '2')"])])
J1=local(*[(a+b)/2 for a,b in zip(pads["('J1', '1')"],pads["('J1', '2')"])])
CX,CY=W/2+1,H/2+1  # cavidade: 1 mm de folga em volta da placa
step=Path(OUT)/'PCB_Referencia.step'
shutil.copyfile(SOURCE,step)
import_data=sw.GetImportFileData(str(step))
import_data.MapConfigurationData=False
error=BYREF()
pcb=sw.LoadFile4(str(step),'r',import_data,error)
assert pcb is not None and error.value==0,('importacao STEP',error.value)
if pcb.GetType==1:  # peça multicorpo
    boxes=[(body,list(body.GetBodyBox)) for body in pcb.GetBodies2(0,True)]
else:  # o STEP do KiCad vem como montagem (placa + componentes): vira submontagem da caixa
    assert pcb.GetType==2,pcb.GetType
    boxes=[(c,list(c.GetBox(False,False))) for c in pcb.GetComponents(False) if not c.IsSuppressed]
assert len(boxes)>=4,'STEP nao contem PCB e componentes esperados'
board=next((body,box) for body,box in boxes
           if abs((box[3]-box[0])/mm-W)<.05 and abs((box[4]-box[1])/mm-H)<.05
           and 1.4<(box[5]-box[2])/mm<2.1)
board_box=board[1]
actual_thickness=(board_box[5]-board_box[2])/mm
center=[(board_box[0]+board_box[3])/2,(board_box[1]+board_box[4])/2,board_box[2]]
max_z=max(box[5] for body,box in boxes)
# Envelope conservador: componentes elevados pela diferenca ate o estoque nominal 2mm.
nominal_stock=2.
assert nominal_stock>=actual_thickness
predicted_top=(max_z-center[2])/mm+6.5+(nominal_stock-actual_thickness)
assert 24-predicted_top>=1.0,('Folga superior insuficiente',predicted_top)
pcb_path=str(Path(OUT)/('PCB_Referencia.SLDPRT' if pcb.GetType==1 else 'PCB_Referencia.SLDASM'))
assert pcb.SaveAs3(pcb_path,0,1)==0

def blind_cut(d,depth):
    return nomeia(d.FeatureManager.FeatureCut3(True,False,False,0,0,depth*mm,0,
        False,False,False,False,0.,0.,False,False,False,False,False,False,False,
        False,False,False,0,0.,False),'Cavidade')  # mesmos 26 argumentos de corte()

def view(d,name):
    d.ShowNamedView2('*Isometric',7);d.ViewZoomtofit2()
    assert d.SaveAs3(str(Path(OUT)/'prints'/name),0,1)==0

def save(d,name):
    assert volume(d)>0
    path=str(Path(OUT)/(name+'.SLDPRT'))
    assert d.SaveAs3(path,0,1)==0
    for ext in ('STEP','STL','3MF'):  # 3MF: entra direto na CLI do Bambu (bambu_fatiar_3mf.py)
        assert d.SaveAs3(str(Path(OUT)/(name+'.'+ext)),0,1)==0
    return path

# Caixa: parede 2, fundo 2.5, apoio PCB z6.5, topo z24. Todos em mm.
d=novo(8);plano(d,0);d.SketchManager.InsertSketch(True)
d.SketchManager.CreateCornerRectangle(-(CX+2)*mm,-(CY+2)*mm,0,(CX+2)*mm,(CY+2)*mm,0)
fecha(d);nomeia(extrude(d,24),'Corpo_Caixa')
eq=d.GetEquationMgr
assert eq.Add2(-1,'"Altura_Caixa" = 24',True)>=0
assert eq.Add2(-1,'"D1@Corpo_Caixa" = "Altura_Caixa"',True)>=0
face(d,0,0,24)
d.SketchManager.CreateCornerRectangle(-CX*mm,-CY*mm,0,CX*mm,CY*mm,0)
fecha(d);blind_cut(d,21.5)
face(d,0,0,2.5)
for x,y in HOLES:
    d.SketchManager.CreateCircleByRadius(x*mm,y*mm,0,2.4*mm)
fecha(d);nomeia(extrude(d,4),'Apoios_PCB')
face(d,*HOLES[0],6.5)
for x,y in HOLES:
    d.SketchManager.CreateCircleByRadius(x*mm,y*mm,0,.85*mm)
fecha(d);blind_cut(d,4.5).Name='Pilotos_1_7'
cor(d,(.16,.49,.53));view(d,'01-caixa-nativa.png')
box_path=save(d,'Caixa');box_doc=d

# Tampa: placa 2mm, torres descem 14.7mm; montagem em z24.
d=novo(8);plano(d,0);d.SketchManager.InsertSketch(True)
d.SketchManager.CreateCornerRectangle(-(CX+2)*mm,-(CY+2)*mm,0,(CX+2)*mm,(CY+2)*mm,0)
fecha(d);nomeia(extrude(d,2),'Placa_Tampa')
plano(d,0);d.SketchManager.InsertSketch(True)
for x,y in HOLES:
    d.SketchManager.CreateCircleByRadius(x*mm,y*mm,0,2.4*mm)
fecha(d)
nomeia(d.FeatureManager.FeatureExtrusion2(True,False,True,0,0,14.7*mm,0,
    False,False,False,False,0.,0.,False,False,False,False,True,True,True,0,0.,False),'Torres_Tampa')
plano(d,0);d.SketchManager.InsertSketch(True)
for x,y in HOLES:
    d.SketchManager.CreateCircleByRadius(x*mm,y*mm,0,1.2*mm)
d.SketchManager.CreateCircleByRadius(LED[0]*mm,LED[1]*mm,0,3.2*mm)
d.SketchManager.CreateCornerRectangle((J1[0]-2)*mm,(J1[1]-3)*mm,0,(J1[0]+2)*mm,(J1[1]+3)*mm,0)
fecha(d);nomeia(corte(d,True),'Aberturas_LED_Conector_Parafusos')
assert all(math.dist(LED,h)>3.2+2.4 and (abs(J1[0]-h[0])>2+2.4 or abs(J1[1]-h[1])>3+2.4) for h in HOLES)
cor(d,(.91,.66,.28));view(d,'02-tampa-nativa.png')
lid_path=save(d,'Tampa');lid_doc=d

mu=sw.GetMathUtility
asm=novo(9);title=asm.GetTitle
I3=[1,0,0,0,1,0,0,0,1]
def transform(component,t):
    arr=win32com.client.VARIANT(pythoncom.VT_ARRAY|pythoncom.VT_R8,I3+[v*mm for v in t]+[1.,0.,0.,0.])
    component.Transform2=win32com.client.Dispatch(mu._oleobj_.InvokeTypes(
        mu._oleobj_.GetIDsOfNames('CreateTransform'),0,1,(9,0),((12,1),),arr))

def add(path,t):
    sw.ActivateDoc3(title,False,0,BYREF())
    c=asm.AddComponent5(path,0,'',False,'',0,0,0)
    assert c is not None,path
    transform(c,t)
    return c

base=add(box_path,(0,0,0));lid=add(lid_path,(0,0,24))
pcb_translation=(-center[0]/mm,-center[1]/mm,6.5-center[2]/mm)
pcbc=add(pcb_path,pcb_translation)
asm.ForceRebuild3(False)
def interference():
    mgr=asm.InterferenceDetectionManager
    mgr.TreatCoincidenceAsInterference=False
    result=mgr.GetInterferences
    record={'count':len(result) if result else 0,'volume_mm3':sum(i.Volume for i in result)/mm**3 if result else 0}
    mgr.Done()
    return record
baseline=interference();assert baseline['count']==0,baseline
view(asm,'03-pcb-caixa-fechada.png')
# Vista aberta: apenas desloca tampa da nova montagem; nao modifica o arquivo da peca.
transform(lid,(0,40,24));asm.ForceRebuild3(False);view(asm,'04-pcb-caixa-aberta.png')
transform(lid,(0,0,24));transform(pcbc,(pcb_translation[0]+2,pcb_translation[1],pcb_translation[2]))
asm.ForceRebuild3(False);counter=interference();assert counter['count']>0,counter
view(asm,'05-contraprova-interferencia.png')
transform(pcbc,pcb_translation);asm.ForceRebuild3(False)
assert interference()['count']==0
asm.ClearSelection2(True)
for c in (base,lid,pcbc):c.Select4(True,NULL,False)
asm.FixComponent();asm.ClearSelection2(True)
assert asm.SaveAs3(str(Path(OUT)/'Modulo_Caixa.SLDASM'),0,1)==0
assert asm.SaveAs3(str(Path(OUT)/'Modulo_Caixa.STEP'),0,1)==0
report={'physical_execution':False,'status':'validado_no_CAD','pcb_source':SOURCE.name,
        'pcb_step_body_thickness_mm':actual_thickness,'stock_nominal_mm':nominal_stock,
        'predicted_component_top_for_2mm_mm':predicted_top,'predicted_lid_clearance_for_2mm_mm':24-predicted_top,
        'pcb_bottom_z_mm':6.5,'enclosure_outer_mm':[2*CX+4,2*CY+4,26],'wall_mm':2,'bottom_mm':2.5,
        'baseline':baseline,'counterproof':counter,'mounting':'componentes posicionados e fixados; nao e assembly cinematico',
        'limitations':['Envelope nominal 2mm conservador; PCB importada preserva a geometria original.',
                       'PTH, montagem eletrica, parafusos, cabos, fixacao e folgas fisicas nao homologados.']}
Path(OUT,'validacao.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print('ok: caixa e tampa nativas no SolidWorks, PCB real importada e interferencia conferida',OUT)
