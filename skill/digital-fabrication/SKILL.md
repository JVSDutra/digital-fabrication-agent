---
name: digital-fabrication
description: "Coordena fluxos entre CAD, malhas, PCB/CAM e fatiamento. Use em pedidos de fabricação digital que cruzem ferramentas ou exijam escolher uma cadeia de preparação, validação e entrega."
---

# Agente de fabricação digital

1. Identifique artefato, dimensão/unidade, material, finalidade e máquinas disponíveis. Use os padrões do projeto consumidor; esta base não contém perfis ou credenciais de oficina.
2. Escolha a cadeia mínima: `solidworks-agent` para CAD nativo, `blender-fabrication` para malhas/renders, `pcb-cam` para eletrônica/CAM e `slicer-fabrication` para impressão. Leia só as skills pertinentes, se instaladas; caso contrário use os `SKILL.md` irmãos como referência, sem presumir ferramentas disponíveis.
3. Defina entradas/saídas e checks de cada passagem. STL precisa de unidade declarada; malha não preserva árvore CAD; Gerber não substitui projeto elétrico; 3MF pode conter configurações e G-code.
4. Prefira CLI/API oficial quando atender ao objetivo. Um MCP dá acesso às ferramentas, não as instala nem cria sandbox. Serial e sessões de aplicativo têm posse exclusiva.
5. Gere em cópia/pasta nova, valide contra requisitos e registre versões, perfis, resultados e hashes quando houver rastreabilidade de fabricação.
6. Diferencie preparar, validar, enviar e iniciar fabricação. Um pedido explícito de imprimir pode autorizar esse job; não exige reconfirmação redundante se contexto e autorização já forem suficientes. Interrompa para informação realmente ausente ou condição física não verificada; não burle controles da integração.

Estado: base documental, sem ensaio integrado entre os cinco programas. Consulte o plano de exemplos no repositório antes de afirmar capacidades demonstradas.
