---
name: blender-fabrication
description: "Prepara scripts bpy para inspeção de malhas e renderização técnica no Blender em um fluxo de fabricação digital. Use quando Blender for o aplicativo alvo ou houver conversão e escala de malha a validar."
---

# Blender: malha e apresentação técnica

- Confira versão e ajuda do Blender. Para lote, prefira `--background --python`; Python externo não implica módulo `bpy` compatível.
- Ao abrir `.blend`, use `--disable-autoexec` antes do arquivo; `--python-exit-code 1` deve preceder `--python`. Script explícito continua executando código: revise seus efeitos.
- Receba unidade, dimensão física esperada e eixos. Verifique dimensões transformadas, escala, normais e componentes; não derive medida pelo render nem presuma unidade de STL.
- Preserve entrada e exporte para saída nova. Não presuma STEP nativo, B-rep ou histórico paramétrico do SolidWorks dentro do Blender.
- Um MCP é opcional para sessão interativa; avalie execução de código, rede e telemetria antes de instalar. Não altere uma sessão com chamadas Python concorrentes.
- Para fabricação, declare limitações de manifold, espessura, orientação e material. Render e malha fechada não comprovam desempenho físico.

Fontes: [CLI Blender](https://docs.blender.org/manual/en/latest/advanced/command_line/arguments.html), [bpy](https://docs.blender.org/api/current/index.html), [threads na documentação oficial](https://github.com/blender/blender/blob/main/doc/python_api/rst/info_gotchas_threading.rst). Procedimento documental, sem ensaio funcional desta skill.
