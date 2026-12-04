---
name: solidworks-agent
description: "Opera o SolidWorks aberto no Windows pelo servidor MCP local (API COM) para criar, editar, conferir e exportar peças, montagens e desenhos (STL, STEP, PDF). Use para tarefas explicitamente no SolidWorks; outros aplicativos CAD exigem suas próprias interfaces."
---

# Agente do SolidWorks

## Requisitos
- Windows com o **SolidWorks aberto e licenciado**.
- Servidor MCP `solidworks` registrado no agente (ver README do repositório). Ferramentas prontas: `connect_solidworks`, `create_sketch_on_face`, `draw_*`, `extrude_sketch`, `cut_extrude`, `save_document` e outras. Ferramenta coringa: `execute_python` (Python com a variável global `sw` = aplicativo do SolidWorks).
- A API COM atende um pedido por vez: **nunca** rode duas chamadas ao SolidWorks em paralelo.

## Fluxo
1. `connect_solidworks` primeiro, sempre (sem isso outras ferramentas falham com `'NoneType' object is not callable`).
2. Confirme com a pessoa: peça nova, peça aberta ou cópia de teste; unidade `mm`.
3. **Não sobrescreva** arquivo existente sem confirmação. Antes de editar, salve uma cópia (`Item_V0.x.0-bkp-AAAA-MM-DD`).
4. `execute_python` roda código arbitrário com as permissões do usuário: apresente o código exato e obtenha aprovação antes de executá-lo. Prefira ferramentas específicas quando atenderem à tarefa. A skill não é uma sandbox nem restringe tecnicamente o servidor.
5. Modele em passos pequenos e **confira cada passo com números**: caixa (`GetPartBox`), volume e massa (`Extension.CreateMassProperty`), contagem de faces cilíndricas, interferência. Exporte um PNG (`SaveAs3(...png)`) e leia a imagem quando a forma importar.
6. Dê nomes legíveis às features (`f.Name = 'Placa_Base'`) e dirija as medidas principais por variáveis globais e equações.
7. Exporte o que foi pedido (STL/STEP/PDF) e relate o que foi conferido e o que não foi.

## Adapte à sua oficina (edite esta seção)
- **FDM (ex.: Bambu Lab A1):** folga de encaixe 0,20 a 0,30 mm; parede mínima 1,2 a 1,6 mm.
- **Resina:** furos de drenagem e respiro em cavidades fechadas.
- **CNC/laser:** raio da fresa nos cantos internos; kerf do laser.
- **Pastas e versões:** diga aqui onde salvar (ex.: `01_CAD/Item/V0.1.0`) e o que nunca vai para o Git (SLDPRT, SLDASM, STL).

## Lições (contornos já testados; acrescente os seus com o motivo)
- **Templates em outro idioma:** `create_new_part` e `create_sketch` (que procura "Top Plane") falham. Use `sw.NewDocument(sw.GetUserPreferenceStringValue(8), 0, 0, 0)` (8 peça, 9 montagem, 10 desenho) e selecione o 1º plano da árvore pelo tipo `RefPlane`.
- **Perfil aberto:** `draw_line` e `draw_arc` não fundem as pontas. Para rasgos use `SketchManager.CreateSketchSlot`; antes de cortar, confira `all(c.IsClosed for c in sm.ActiveSketch.GetSketchContours)`.
- **Seleção não passa de uma chamada para outra:** selecione e crie a feature na mesma `execute_python` (ex.: filete com `FeatureFillet3(195, r, 0,0,0,0,0, NULL×7)`).
- **Achar arestas pela geometria:** `e.GetStartVertex` é `None` em arestas circulares; vértice tem `.GetPoint`.
- **`NULL` em parâmetros de objeto:** `win32com.client.VARIANT(pythoncom.VT_DISPATCH, None)`; passar `None` dá "Tipo não correspondente".
- **Propriedade x método no late binding:** propriedades sem parênteses (`f.Name`, `e.GetStartVertex`, `d.Extension.CreateMassProperty`); métodos com (`body.GetEdges()`, `d.GetBodies2(0, True)`). "Membro não encontrado" quase sempre é isso.
- **Corte cego:** `FeatureCut3(True, False, False, 0, 0, prof, 0, False×4, 0.0, 0.0, False×10, 0, 0.0, False)`; passante: 4º parâmetro = 1.
- **Padrão linear:** `FeatureLinearPattern4` tem 20 parâmetros. Direção 1 = marca 1, direção 2 = marca 2, feature = marca 4. Confira o número de instâncias: se uma direção sair da peça, inverta (`FlipDir`).
- **Equações:** leia e escreva com `eq._oleobj_.Invoke(GetIDsOfNames('Equation'), ...)`; **busque o índice pelo nome a cada escrita** (a ordem muda depois de editar); defina variável antes de usar; supressão por parâmetro com `IIF`.
- **Material:** `SetMaterialPropertyName2("", "SOLIDWORKS Materials", "6061 Alloy")`; numa peça recém-criada a 1ª aplicação pode não pegar: confira a densidade e reaplique.
- **Montagem sem mates:** `AddComponent5` + `Transform2`. `MathUtility.CreateTransform` falha por late binding; chame tipado: `mu._oleobj_.InvokeTypes(mu._oleobj_.GetIDsOfNames('CreateTransform'), 0, 1, (9, 0), ((12, 1),), arr)`.
- **Interferência:** `InterferenceDetectionManager` (`TreatCoincidenceAsInterference = False`, `GetInterferences`, `Done()`). Faça uma contraprova com sobreposição proposital.
- **Desenho:** `Create3rdAngleViews2`, `CreateDrawViewFromModelView3`, `InsertModelAnnotations3`; a vista isométrica nasce em escala 1:1, iguale à das outras. Geometria sem cota no sketch não ganha cota no desenho.
- **Dois arquivos com o mesmo nome** podem conflitar na sessão: identifique os documentos e peça ao operador para resolver a colisão antes de trocar de pasta. Não use `CloseAllDocuments` nem descarte alterações como contorno automático.
- **Diálogos modais** (Equations, avisos) travam a API e não saem em print: feche antes de operar.

## Proibições
- Rodar duas chamadas COM ao mesmo tempo.
- Liberar arquivo para fabricação sem conferência dimensional e aprovação de uma pessoa.
- Gravar senhas, chaves ou caminhos pessoais em scripts que vão para repositório público.
