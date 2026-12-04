# Demo completa: flange paramétrica + pino + montagem + desenho + exportações.
# Rode dentro da ferramenta `execute_python` do servidor MCP do SolidWorks (variável global `sw`).
# SOLIDWORKS_DEMO_OUT pode indicar uma pasta absoluta NOVA; nunca sobrescreve uma rodada anterior.
# Geometria testada historicamente no SOLIDWORKS 2025 (33.1), templates em português.
import os, tempfile, uuid
import win32com.client, pythoncom

if not __debug__:
    raise RuntimeError('Execute sem -O: as verificações geométricas usam assert.')
if globals().get('sw') is None:
    raise RuntimeError('Execute no contexto do MCP, com sw conectado e código aprovado.')
OUT = os.environ.get('SOLIDWORKS_DEMO_OUT')
if OUT is None:
    OUT = os.path.join(tempfile.gettempdir(), 'solidworks-agent-demo-' + uuid.uuid4().hex)
if not os.path.isabs(OUT) or (os.name == 'nt' and not os.path.splitdrive(OUT)[0]):
    raise ValueError('SOLIDWORKS_DEMO_OUT deve ser um caminho absoluto para uma pasta nova.')
OUT = os.path.abspath(OUT)
# Guarda antes de qualquer operação COM. Uma pasta existente (até vazia) bloqueia a execução.
os.makedirs(OUT, exist_ok=False)
print('Nova rodada:', OUT)
mm = 0.001
NULL = win32com.client.VARIANT(pythoncom.VT_DISPATCH, None)
BYREF = lambda: win32com.client.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
os.makedirs(os.path.join(OUT, "saidas"))
os.makedirs(os.path.join(OUT, "prints"))


def novo(tipo):  # 8 = peça, 9 = montagem, 10 = desenho (template padrão do usuário, qualquer idioma)
    sw.NewDocument(sw.GetUserPreferenceStringValue(tipo), 0, 0, 0)
    return sw.ActiveDoc


def plano_frontal(d):  # 1o plano da árvore = frontal, qualquer que seja o idioma do template
    f = d.FirstFeature
    while f.GetTypeName2 != 'RefPlane':
        f = f.GetNextFeature
    d.ClearSelection2(True)
    assert f.Select2(False, 0)


def sketch_na_face(d, x, y, z):
    d.ClearSelection2(True)
    assert d.Extension.SelectByID2('', 'FACE', x*mm, y*mm, z*mm, False, 0, NULL, 0), (x, y, z)
    d.SketchManager.InsertSketch(True)


def fecha_sketch(d):
    d.SketchManager.InsertSketch(True)
    f = d.FeatureByPositionReverse(0)  # último item da árvore = sketch recém-fechado
    d.ClearSelection2(True)
    f.Select2(False, 0)


def extrude(d, prof):
    return d.FeatureManager.FeatureExtrusion2(True, False, False, 0, 0, prof*mm, 0, False, False, False, False,
                                              0, 0, False, False, False, False, True, True, True, 0, 0, False)


def corte(d, prof=None):  # prof=None -> passante
    t = 1 if prof is None else 0
    return d.FeatureManager.FeatureCut3(True, False, False, t, 0, (prof or 0)*mm, 0, False, False, False, False,
                                        0.0, 0.0, False, False, False, False, False, False, False, False, False,
                                        False, 0, 0.0, False)


def nomeia(f, nome):
    assert f is not None, nome
    f.Name = nome
    return f


def furos(d, r):  # faces cilíndricas de raio r (mm)
    return sum(1 for f in d.GetBodies2(0, True)[0].GetFaces()
               if f.GetSurface.IsCylinder and abs(f.GetSurface.CylinderParams[6] - r*mm) < 1e-7)


def cor(d, rgb):
    d.GetBodies2(0, True)[0].MaterialPropertyValues2 = win32com.client.VARIANT(
        pythoncom.VT_ARRAY | pythoncom.VT_R8, list(rgb) + [1, 1, 0.5, 0.4, 0, 0])


# ---------------------------------------------------------------- 1) flange
d = novo(8)
sm, fm = d.SketchManager, d.FeatureManager
plano_frontal(d); sm.InsertSketch(True)
sm.CreateCornerRectangle(-60*mm, -40*mm, 0, 60*mm, 40*mm, 0)
fecha_sketch(d); nomeia(extrude(d, 10), 'Placa_Base')

sketch_na_face(d, 0, 0, 10); sm.CreateCircleByRadius(0, 0, 0, 20*mm)
fecha_sketch(d); nomeia(extrude(d, 25), 'Cubo')

sketch_na_face(d, 0, 0, 35); sm.CreateCircleByRadius(0, 0, 0, 8*mm)
fecha_sketch(d); nomeia(corte(d), 'Furo_Central')

sketch_na_face(d, 40, 25, 10)
sm.CreatePolygon(40*mm, 22*mm, 0, 48*mm, 22*mm, 0, 6, True)
sm.CreateSketchSlot(0, 0, 8*mm, -45*mm, -25*mm, 0, -25*mm, -25*mm, 0, 0, 0, 0, 1, False)
assert all(c.IsClosed for c in sm.ActiveSketch.GetSketchContours), 'perfil aberto'
fecha_sketch(d); nomeia(corte(d, 5), 'Bolsao_Hex_e_Rasgo')

sketch_na_face(d, -50, -30, 10); sm.CreateCircleByRadius(-50*mm, -30*mm, 0, 3*mm)
fecha_sketch(d); nomeia(corte(d), 'Furo_Fixacao')

# padrão 2x2: direção 1 = aresta em X, direção 2 = aresta em Y (sentido testado: o certo dá 4 furos)
for flip2 in (True, False):
    d.ClearSelection2(True)
    d.Extension.SelectByID2('', 'EDGE', 0, -40*mm, 0, False, 1, NULL, 0)
    d.Extension.SelectByID2('', 'EDGE', -60*mm, 0, 0, True, 2, NULL, 0)
    d.Extension.SelectByID2('Furo_Fixacao', 'BODYFEATURE', 0, 0, 0, True, 4, NULL, 0)
    p = nomeia(fm.FeatureLinearPattern4(2, 100*mm, 2, 60*mm, False, flip2, 'NULL', 'NULL', False, False,
                                        *[False]*10), 'Padrao_Furos')
    if furos(d, 3) == 4:
        break
    d.ClearSelection2(True); p.Select2(False, 0); d.EditDelete()
assert furos(d, 3) == 4

# filete nas 4 arestas verticais da placa (achadas pela geometria; arestas circulares não têm vértice)
d.ClearSelection2(True)
for e in d.GetBodies2(0, True)[0].GetEdges():
    a, b = e.GetStartVertex, e.GetEndVertex
    if a is None or b is None:
        continue
    s, t = a.GetPoint, b.GetPoint
    if abs(s[0]-t[0]) < 1e-6 and abs(s[1]-t[1]) < 1e-6 and abs(abs(s[0])-60*mm) < 1e-6 and abs(abs(s[1])-40*mm) < 1e-6:
        e.Select4(True, NULL)
assert d.SelectionManager.GetSelectedObjectCount2(-1) == 4
nomeia(fm.FeatureFillet3(195, 8*mm, 0, 0, 0, 0, 0, NULL, NULL, NULL, NULL, NULL, NULL, NULL), 'Filete_Cantos')

d.ClearSelection2(True)
assert d.Extension.SelectByID2('', 'EDGE', 20*mm, 0, 35*mm, False, 0, NULL, 0)
nomeia(fm.InsertFeatureChamfer(4, 1, 1*mm, 0.785398, 0, 0, 0, 0), 'Chanfro_Cubo')

# variáveis globais e equações dirigindo cotas
eq = d.GetEquationMgr
o = eq._oleobj_
EQ = o.GetIDsOfNames('Equation')
for s in ['"Espessura" = 10', '"Altura_Cubo" = 25', '"Raio_Canto" = 8',
          '"D1@Placa_Base" = "Espessura"', '"D1@Cubo" = "Altura_Cubo"', '"D1@Filete_Cantos" = "Raio_Canto"']:
    assert eq.Add2(-1, s, True) >= 0, s
d.ForceRebuild3(False)
altura = lambda: round(d.GetPartBox(True)[5] / mm, 3)


def muda_var(nome, valor):  # busca o índice a cada escrita: a ordem das equações muda depois de editar
    i = next(k for k in range(eq.GetCount) if o.Invoke(EQ, 0, 3, True, k).startswith('"%s"' % nome))
    o.Invoke(EQ, 0, pythoncom.DISPATCH_PROPERTYPUT, False, i, '"%s" = %s' % (nome, valor))
    d.ForceRebuild3(False)


muda_var('Altura_Cubo', 40); assert altura() == 50, altura()
muda_var('Altura_Cubo', 25); assert altura() == 35, altura()

# material, cor, propriedades e massa
d.SetMaterialPropertyName2("", "SOLIDWORKS Materials", "6061 Alloy")
cor(d, (0.16, 0.45, 0.75))
cpm = d.Extension.CustomPropertyManager("")
cpm.Add3("Descricao", 30, "Flange exemplo", 2); cpm.Add3("Versao", 30, "V0.1.0", 2)
d.ForceRebuild3(False)
for _ in range(3):  # numa peça recém-criada a 1a aplicação do material às vezes não pega
    mp = d.Extension.CreateMassProperty
    if abs(mp.Density - 2700) < 1:
        break
    d.SetMaterialPropertyName2("", "SOLIDWORKS Materials", "6061 Alloy"); d.ForceRebuild3(False)
vol = mp.Volume / mm**3
print('flange: volume %.0f mm3, massa %.1f g' % (vol, mp.Mass * 1000))
assert abs(vol - 116754) < 50, vol            # conferido à mão: placa + cubo - furos - bolsões - filetes
assert abs(mp.Density - 2700) < 1, mp.Density  # 6061 aplicado

flange = os.path.join(OUT, "Flange_Exemplo.SLDPRT")
d.ShowNamedView2("*Isometric", 7); d.ViewZoomtofit2()
assert d.SaveAs3(flange, 0, 1) == 0
for ext in ("STL", "STEP"):
    assert d.SaveAs3(os.path.join(OUT, "saidas", "Flange_Exemplo." + ext), 0, 1) == 0
assert d.SaveAs3(os.path.join(OUT, "prints", "01_flange_iso.png"), 0, 1) == 0

# ---------------------------------------------------------------- 2) pino (revolução)
p = novo(8)
plano_frontal(p); sm = p.SketchManager; sm.InsertSketch(True)
pts = [(0, 0), (7.9, 0), (7.9, 50), (12, 50), (12, 55), (0, 55)]   # x = raio, y = eixo
for a, b in zip(pts, pts[1:] + pts[:1]):
    sm.CreateLine(a[0]*mm, a[1]*mm, 0, b[0]*mm, b[1]*mm, 0)
sm.CreateCenterLine(0, -10*mm, 0, 0, 65*mm, 0)
fecha_sketch(p)
nomeia(p.FeatureManager.FeatureRevolve2(True, True, False, False, False, False, 0, 0, 6.283185307179586, 0,
                                        False, False, 0, 0, 0, 0, 0, False, False, True), 'Pino_Revolucao')
p.SetMaterialPropertyName2("", "SOLIDWORKS Materials", "AISI 304")
cor(p, (0.85, 0.55, 0.1))
pino = os.path.join(OUT, "Pino_Exemplo.SLDPRT")
assert p.SaveAs3(pino, 0, 1) == 0

# ---------------------------------------------------------------- 3) montagem por transformação + interferência
mu = sw.GetMathUtility
a = novo(9)
tit = a.GetTitle


def transforma(c, rot, t):
    arr = win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, rot + [t[0]*mm, t[1]*mm, t[2]*mm, 1.0, 0, 0, 0])
    # chamada tipada: CreateTransform falha por late binding
    c.Transform2 = win32com.client.Dispatch(
        mu._oleobj_.InvokeTypes(mu._oleobj_.GetIDsOfNames('CreateTransform'), 0, 1, (9, 0), ((12, 1),), arr))


def poe(path, rot, t):
    sw.OpenDoc6(path, 1, 1 | 64, "", BYREF(), BYREF())
    asm = sw.ActivateDoc3(tit, False, 0, BYREF())
    c = asm.AddComponent5(path, 0, "", False, "", 0, 0, 0)
    transforma(c, rot, t)
    return asm, c


def interferencias(asm):
    idm = asm.InterferenceDetectionManager
    idm.TreatCoincidenceAsInterference = False
    r = idm.GetInterferences
    n, v = (len(r), sum(i.Volume for i in r) / mm**3) if r else (0, 0.0)
    idm.Done()
    return n, round(v, 1)


Y_PARA_Z = [1, 0, 0, 0, 0, 1, 0, -1, 0]      # eixo do pino (Y) vira Z
asm, _ = poe(flange, [1, 0, 0, 0, 1, 0, 0, 0, 1], (0, 0, 0))
asm, cp = poe(pino, Y_PARA_Z, (0, 0, -17))   # contraprova: 2 mm para dentro do cubo
asm.ForceRebuild3(False)
n, v = interferencias(asm)
print('contraprova', n, v)
assert n == 1 and abs(v - 502.7) < 1          # anel da cabeça: pi*(12^2-8^2)*2
transforma(cp, Y_PARA_Z, (0, 0, -15)); asm.ForceRebuild3(False)
assert interferencias(asm) == (0, 0)
asm.ClearSelection2(True)
for c in asm.GetComponents(True):
    c.Select4(True, NULL, False)
asm.FixComponent(); asm.ClearSelection2(True)
asm.ShowNamedView2("*Isometric", 7); asm.ViewZoomtofit2()
assert asm.SaveAs3(os.path.join(OUT, "Conjunto_Flange_Pino.SLDASM"), 0, 1) == 0
assert asm.SaveAs3(os.path.join(OUT, "prints", "02_conjunto_iso.png"), 0, 1) == 0

# ---------------------------------------------------------------- 4) desenho com 3 vistas + isométrica -> PDF
dr = sw.NewDocument(sw.GetUserPreferenceStringValue(10), 12, 0.297, 0.210)   # A4 paisagem
dr = sw.ActiveDoc
assert dr.Create3rdAngleViews2(flange)
assert dr.CreateDrawViewFromModelView3(flange, "*Isometric", 0.235, 0.150, 0) is not None
dr.InsertModelAnnotations3(0, 32776, True, True, False, True)   # cotas do modelo
vs, v = [], dr.GetFirstView.GetNextView                          # a 1a "vista" é a folha
while v:
    vs.append(v); v = v.GetNextView
vs[-1].ScaleDecimal = vs[0].ScaleDecimal
for v, pos in zip(vs, [(0.075, 0.075), (0.075, 0.150), (0.170, 0.075), (0.235, 0.150)]):
    v.Position = win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, list(pos))
nota = dr.InsertNote("FLANGE EXEMPLO V0.1.0 - gerado por agente via API do SolidWorks\n"
                     "Material: 6061 | Massa: %.1f g | Unidades: mm" % (mp.Mass * 1000))
nota.GetAnnotation.SetPosition2(0.020, 0.200, 0)
dr.ForceRebuild3(False)
assert dr.SaveAs3(os.path.join(OUT, "Flange_Exemplo.SLDDRW"), 0, 1) == 0
assert dr.SaveAs3(os.path.join(OUT, "saidas", "Flange_Exemplo_desenho.pdf"), 0, 1) == 0
print('ok: tudo gerado em', OUT)
