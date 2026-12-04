# Exemplo 2 paramétrico: base + braço + pino ligados a um arquivo de parâmetros, mates e interferência (0°, 45°, pino retirado, variações).
# Unidades: mm. Só cria arquivos novos em OUT; as medidas principais ficam em parametros-compartilhados.txt.
# Rodar, com o SolidWorks aberto: python solidworks_suporte_parametrico.py <pasta-nova-absoluta>
import math, os, sys, json
from pathlib import Path
import win32com.client, pythoncom

if not __debug__:
    raise RuntimeError('Execute sem -O: as verificações usam assert.')
if len(sys.argv) != 2 or not Path(sys.argv[1]).is_absolute():
    sys.exit("Uso: python solidworks_suporte_parametrico.py <pasta-nova-absoluta>")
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
    d = sw.ActiveDoc
    _globals(d)
    return d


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



# Parametros compartilhados: alterar o arquivo e reconstruir as pecas/assembly.
# Os arquivos anteriores nao sao abertos, salvos ou fechados por este script.
PARAM = Path(OUT) / 'parametros-compartilhados.txt'
VALUES = dict(Diametro_Pino=6.0, Folga_Diametral=0.4, Comprimento_Braco=43.0,
              Recuo_Furos_Sensor=13.0)
PENDING = {}
DOCS = []

def _write_parameters(values):
    lines=['"%s" = %.8g' % (k,v) for k,v in values.items()]
    lines += ['"Diametro_Furo" = "Diametro_Pino" + "Folga_Diametral"',
              '"Posicao_Furos_Sensor" = "Comprimento_Braco" - "Recuo_Furos_Sensor"']
    PARAM.write_text('\n'.join(lines)+'\n', encoding='utf-8')

_write_parameters(VALUES)

def _globals(d):
    eq=d.GetEquationMgr
    for line in PARAM.read_text(encoding='utf-8').splitlines():
        assert eq.Add2(-1,line,True)>=0,line
    eq.FilePath=str(PARAM)
    eq.LinkToFile=True
    assert eq.UpdateValuesFromExternalEquationFile, 'Falha ao vincular parametros'
    DOCS.append(d)

def _dim(d, segment, location, expression):
    d.ClearSelection2(True)
    assert segment.Select4(False,NULL)
    display=d.AddDimension2(*(v*mm for v in location))
    assert display is not None,'Falha ao criar cota'
    dimension=display.GetDimension2(0)
    PENDING.setdefault(d.GetTitle,[]).append((dimension,expression))
    return dimension

def _fixed_point(d, point):
    d.ClearSelection2(True)
    assert point.Select4(False,NULL)
    d.SketchAddConstraints('sgFIXED')
    d.ClearSelection2(True)

def _circle_diameter(d,circle,location,expression):
    _fixed_point(d,circle.GetCenterPoint2)
    d.ClearSelection2(True)
    assert circle.Select4(False,NULL)
    display=d.AddDiameterDimension2(*(v*mm for v in location))
    assert display is not None,'Falha ao cotar diametro'
    PENDING.setdefault(d.GetTitle,[]).append((display.GetDimension2(0),expression))

def _flush(d):
    for dimension,expression in PENDING.pop(d.GetTitle,[]):
        name='@'.join(dimension.FullName.split('@')[:2])
        line='"%s" = %s' % (name,expression)
        assert d.GetEquationMgr.Add2(-1,line,True)>=0,line

def fecha(d):  # as equações reconstroem a peça e limpam a seleção: selecionar o esboço depois delas
    d.SketchManager.InsertSketch(True)
    _flush(d)
    f = d.FeatureByPositionReverse(0)
    assert f.GetTypeName2 == 'ProfileFeature', f.GetTypeName2
    d.ClearSelection2(True)
    assert f.Select2(False, 0)

_original_furo=furo_em_x

def furo_em_x(d,y,z,r,nome):
    plano(d,2);d.SketchManager.InsertSketch(True)
    m=d.SketchManager.ActiveSketch.ModelToSketchTransform.ArrayData
    p=(0.,y*mm,z*mm)
    u,v=(sum(p[i]*m[3*i+j] for i in range(3))+m[9+j] for j in range(2))
    circle=d.SketchManager.CreateCircleByRadius(u,v,0,r*mm)
    _circle_diameter(d,circle,(u/mm+5,v/mm+5,0),'"Diametro_Furo"')
    fecha(d)
    return nomeia(corte(d,dois_lados=True),nome)

def _arm_profile(d):
    segments=d.SketchManager.CreateCornerRectangle(-6*mm,-5*mm,0,6*mm,38*mm,0)
    points=[p for line in segments for p in (line.GetStartPoint2,line.GetEndPoint2)]
    anchor=next(p for p in points if abs(p.X/mm+6)<1e-5 and abs(p.Y/mm+5)<1e-5)
    _fixed_point(d,anchor)
    vertical=next(line for line in segments if abs(line.GetStartPoint2.X-line.GetEndPoint2.X)<1e-8)
    horizontal=next(line for line in segments if abs(line.GetStartPoint2.Y-line.GetEndPoint2.Y)<1e-8)
    _dim(d,vertical,(-12,15,0),'"Comprimento_Braco"')
    _dim(d,horizontal,(0,-10,0),'12')

def _sensor_hole(d,x):
    sm=d.SketchManager
    guide=sm.CreateLine(x*mm,0,0,x*mm,30*mm,0)
    guide.ConstructionGeometry=True
    _fixed_point(d,guide.GetStartPoint2)
    d.ClearSelection2(True);guide.Select4(False,NULL);d.SketchAddConstraints('sgVERTICAL')
    circle=sm.CreateCircleByRadius(x*mm,30*mm,0,1.2*mm)
    d.ClearSelection2(True)
    assert guide.GetEndPoint2.Select4(False,NULL)
    assert circle.GetCenterPoint2.Select4(True,NULL)
    d.SketchAddConstraints('sgCOINCIDENT')
    _dim(d,guide,(x+2,16,0),'"Posicao_Furos_Sensor"')
    d.ClearSelection2(True);circle.Select4(False,NULL)
    display=d.AddDiameterDimension2((x+3)*mm,32*mm,0)
    assert display is not None
    PENDING.setdefault(d.GetTitle,[]).append((display.GetDimension2(0),'2.4'))


# ---------------------------------------------------------------- base bifurcada (z 0..24)
d = novo(8); sm = d.SketchManager
plano(d, 0); sm.InsertSketch(True)
sm.CreateCornerRectangle(-25*mm, -20*mm, 0, 25*mm, 20*mm, 0)
fecha(d); nomeia(extrude(d, 4), 'Placa')
face(d, 0, 0, 4)
sm.CreateCornerRectangle(-13*mm, -8*mm, 0, -7*mm, 8*mm, 0)
sm.CreateCornerRectangle(7*mm, -8*mm, 0, 13*mm, 8*mm, 0)
fecha(d); nomeia(extrude(d, 20), 'Orelhas')
furo_em_x(d, 0, 18, 3.2, 'Furo_Pivo')
face(d, 19, 0, 4)
for x in (-19, 19):
    for y in (-13, 13):
        sm.CreateCircleByRadius(x*mm, y*mm, 0, 1.7*mm)
fecha(d); nomeia(corte(d), 'Furos_Fixacao')
cor(d, (0.16, 0.49, 0.53))
base_doc=d
base = salva_peca(d, 'Base_parametrica_R07', 50*40*4 + 2*6*16*20 - 4*PI*1.7**2*4 - 2*PI*3.2**2*6)

# ---------------------------------------------------------------- braço (local z 0..10; na montagem z 13..23)
d = novo(8); sm = d.SketchManager
plano(d, 0); sm.InsertSketch(True)
_arm_profile(d)
fecha(d); nomeia(extrude(d, 10), 'Braco')
furo_em_x(d, 0, 5, 3.2, 'Furo_Pivo')
face(d, 0, 20, 10)
for x in (-3, 3):
    _sensor_hole(d,x)
fecha(d); nomeia(corte(d), 'Furos_Sensor')
cor(d, (0.91, 0.66, 0.28))
arm_doc=d
braco = salva_peca(d, 'Braco_parametrico_R07', 12*43*10 - PI*3.2**2*12 - 2*PI*1.2**2*10)

# ---------------------------------------------------------------- pino Ø6 x 30 (local ao longo de Z)
d = novo(8); sm = d.SketchManager
plano(d, 0); sm.InsertSketch(True)
circle=sm.CreateCircleByRadius(0, 0, 0, 3*mm)
_circle_diameter(d,circle,(8,8,0),'"Diametro_Pino"')
fecha(d); nomeia(extrude(d, 30), 'Pino')
cor(d, (0.44, 0.51, 0.67))
pin_doc=d
pino = salva_peca(d, 'Pino_parametrico_R07', PI*9*30)

# ---------------------------------------------------------------- montagem por transformação
mu = sw.GetMathUtility
a = novo(9); tit = a.GetTitle
I3 = [1, 0, 0, 0, 1, 0, 0, 0, 1]


def transforma(c, rot, t):  # rot: linhas = imagens de X, Y, Z
    arr = win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, rot + [t[0]*mm, t[1]*mm, t[2]*mm, 1.0, 0, 0, 0])
    c.Transform2 = win32com.client.Dispatch(
        mu._oleobj_.InvokeTypes(mu._oleobj_.GetIDsOfNames('CreateTransform'), 0, 1, (9, 0), ((12, 1),), arr))


def poe(path, rot, t):
    sw.OpenDoc6(path, 1, 1 | 64, '', BYREF(), BYREF())
    asm = sw.ActivateDoc3(tit, False, 0, BYREF())
    c = asm.AddComponent5(path, 0, '', False, '', 0, 0, 0)
    assert c is not None, path
    transforma(c, rot, t)
    return asm, c


def braco_em(c, graus, dx=0.0):  # gira em torno do eixo X do pivô (y=0, z=18)
    s, k = math.sin(math.radians(graus)), math.cos(math.radians(graus))
    transforma(c, [1, 0, 0, 0, k, s, 0, -s, k], (dx, 5*s, 18 - 5*k))
    asm.ForceRebuild3(False)


def interferencias():
    idm = asm.InterferenceDetectionManager
    idm.TreatCoincidenceAsInterference = False
    r = idm.GetInterferences
    n, v = (len(r), sum(i.Volume for i in r) / mm**3) if r else (0, 0.0)
    idm.Done()
    return n, round(v, 2)


def print_(nome):
    asm.ShowNamedView2('*Isometric', 7); asm.ViewZoomtofit2()
    assert asm.SaveAs3(os.path.join(OUT, 'prints', nome), 0, 1) == 0


asm, cbase = poe(base, I3, (0, 0, 0))
asm, cb = poe(braco, I3, (0, 0, 13))
asm, cp = poe(pino, [0, 0, -1, 0, 1, 0, 1, 0, 0], (-15, 0, 18))  # Z do pino vira X
asm.ForceRebuild3(False)
caixa = [round(v/mm, 2) for v in cp.GetBox(False, False)]
print('caixa do pino', caixa)
assert caixa == [-15, -3, 15, 15, 3, 21], caixa


# Mates reais. Base fixa; braco com rotacao livre; pino com deslizamento axial livre.
asm.ClearSelection2(True);cbase.Select4(False,NULL,False);asm.FixComponent()
asm.ClearSelection2(True)
for component in (cb,cp):
    component.Select4(False,NULL,False);asm.UnfixComponent();asm.ClearSelection2(True)

def _cylinder_face(document,radius):
    for body in document.GetBodies2(0,True):
        for face_ in body.GetFaces():
            surface=face_.GetSurface
            if surface.IsCylinder and abs(surface.CylinderParams[6]/mm-radius)<1e-5:
                return face_
    raise RuntimeError('Face cilindrica nao encontrada')

def _x_face(document,x):
    for body in document.GetBodies2(0,True):
        for face_ in body.GetFaces():
            box=face_.GetBox
            if face_.GetSurface.IsPlane and abs(box[0]/mm-x)<1e-5 and abs(box[3]/mm-x)<1e-5:
                return face_
    raise RuntimeError('Face plana em X nao encontrada')

def _mate(name,kind,component1,face1,component2,face2,distance=0.):
    asm.ClearSelection2(True)
    selected=asm.SelectionManager.CreateSelectData
    selected.Mark=1
    entity1=component1.GetCorrespondingEntity(face1)
    entity2=component2.GetCorrespondingEntity(face2)
    assert entity1.Select4(False,selected)
    assert entity2.Select4(True,selected)
    err=BYREF()
    mate=asm.AddMate5(kind,2,False,distance*mm,distance*mm,distance*mm,1.,1.,0.,0.,0.,False,False,0,err)
    assert mate is not None and err.value==1,(name,err.value)  # swAddMateError_NoError = 1
    feature=asm.FirstFeature  # AddMate5 devolve IMate2; a feature é o último item da pasta de mates
    while feature.GetTypeName2!='MateGroup':
        feature=feature.GetNextFeature
    sub,feature=feature.GetFirstSubFeature,None
    while sub is not None:
        feature,sub=sub,sub.GetNextSubFeature
    feature.Name=name
    asm.ClearSelection2(True)
    return feature

mates=[]
base_hole=_cylinder_face(base_doc,3.2)
mates.append(_mate('Eixo_Braco_Livre',1,cbase,base_hole,cb,_cylinder_face(arm_doc,3.2)))
mates.append(_mate('Folga_Lateral_1mm',5,cbase,_x_face(base_doc,7),cb,_x_face(arm_doc,6),1.))
mates.append(_mate('Eixo_Pino_Deslizante',1,cbase,base_hole,cp,_cylinder_face(pin_doc,3.)))
asm.ForceRebuild3(False)
report={'physical_execution':False,'status':'validacao_em_andamento','mates':[m.Name for m in mates],
        'master_parameters':PARAM.name,'changes':[]}

def _snapshot(name):
    asm.ForceRebuild3(False)
    result={'interference':interferencias(),
            'pin_box_mm':[round(v/mm,5) for v in cp.GetBox(False,False)],
            'arm_box_mm':[round(v/mm,5) for v in cb.GetBox(False,False)],
            'pin_volume_mm3':volume(pin_doc),'arm_volume_mm3':volume(arm_doc),
            'base_volume_mm3':volume(base_doc)}
    assert result['interference'][0]==0,result
    print_(name+'.png')
    assert asm.SaveAs3(os.path.join(OUT,name+'.STEP'),0,1)==0
    return result

def _rebuild(values):
    _write_parameters(values)
    for document in DOCS:
        eq=document.GetEquationMgr
        assert eq.UpdateValuesFromExternalEquationFile,document.GetTitle
        eq.EvaluateAll
        document.ForceRebuild3(False)
    asm.ForceRebuild3(False)

def _solved_transform(component,rotation,translation):
    arr=win32com.client.VARIANT(pythoncom.VT_ARRAY|pythoncom.VT_R8,
        rotation+[v*mm for v in translation]+[1.,0.,0.,0.])
    transform=win32com.client.Dispatch(mu._oleobj_.InvokeTypes(
        mu._oleobj_.GetIDsOfNames('CreateTransform'),0,1,(9,0),((12,1),),arr))
    assert component.SetTransformAndSolve2(transform),'Solver recusou movimento'
    asm.ForceRebuild3(False)

report['baseline']=_snapshot('01-baseline-parametrico')
angle=math.radians(45)
_solved_transform(cb,[1,0,0,0,math.cos(angle),math.sin(angle),0,-math.sin(angle),math.cos(angle)],
                  (0,5*math.sin(angle),18-5*math.cos(angle)))
report['rotation_45']=_snapshot('02-braco-girado-mates')
_solved_transform(cb,I3,(0,0,13))
pin_rotation=[0,0,-1,0,1,0,1,0,0]
_solved_transform(cp,pin_rotation,(20,0,18))
report['pin_removed']=_snapshot('03-pino-retirado-mates')
assert report['pin_removed']['pin_box_mm'][0]>13
_solved_transform(cp,pin_rotation,(-15,0,18))
try:
    values=dict(VALUES,Diametro_Pino=8.)
    _rebuild(values)
    assert abs(volume(pin_doc)-math.pi*4**2*30)<.05
    for document in (base_doc,arm_doc):
        assert cilindros(document,4.2),'Furo nao acompanhou pino'
    report['changes'].append(dict(parameters=values,result=_snapshot('04-pino-8-furos-8_4')))
    _rebuild(VALUES)
    values=dict(VALUES,Comprimento_Braco=58.)
    _rebuild(values)
    expected=12*58*10-math.pi*3.2**2*12-2*math.pi*1.2**2*10
    assert abs(volume(arm_doc)-expected)<.05
    hole_centers=cilindros(arm_doc,1.2)
    assert len(hole_centers)>=2 and all(abs(origin[1]-45)<1e-3 for origin,axis in hole_centers)
    report['changes'].append(dict(parameters=values,result=_snapshot('05-braco-58-furos-deslocados')))
finally:
    _rebuild(VALUES)
report['restored']=_snapshot('06-restaurado')
assert abs(report['restored']['arm_volume_mm3']-report['baseline']['arm_volume_mm3'])<.05
for document in DOCS:
    if document.GetPathName:
        errors,warnings=BYREF(),BYREF()
        assert document.Save3(1,errors,warnings),(document.GetTitle,errors.value,warnings.value)
assert asm.SaveAs3(os.path.join(OUT,'Conjunto_Parametrico_R07.SLDASM'),0,1)==0
report['status']='validado_no_CAD'
report['equations']={document.GetTitle:[document.GetEquationMgr._oleobj_.Invoke(
    document.GetEquationMgr._oleobj_.GetIDsOfNames('Equation'),0,3,True,i)
    for i in range(document.GetEquationMgr.GetCount)] for document in DOCS}
Path(OUT,'validacao.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print('ok: equacoes, mates, duas mudancas e restauracao conferidos em',OUT)
