# Exemplo 1: cupom de encaixe no OrcaSlicer

[← Voltar ao README](../../README.md) · [🇺🇸 English](01-cupom-orca.en.md)

| | |
|---|---|
| **O que é** | Uma placa de 60 × 24 × 3 mm com três furos e três pinos de Ø 6 mm, com folgas de 0,2, 0,4 e 0,6 mm. Depois de impresso, mostra qual encaixe a sua impressora entrega. |
| **Programas** | OrcaSlicer nightly (aba Design, com MCP), Bambu Studio (CLI), Blender (render) |
| **Nível** | Simples |
| **Scripts principais** | [`orca_coupon.py`](../../examples/orca_coupon.py), [`orca_complete_coupon.py`](../../examples/orca_complete_coupon.py) |
| **Apoio** | [`orca_mcp_client.py`](../../examples/orca_mcp_client.py) (cliente do MCP), [`compare_bambu.py`](../../examples/compare_bambu.py) (conferência no Bambu), [`render_models.py`](../../examples/render_models.py) (render) |

> **100% feito por agentes de IA**, operando os programas no computador; a pessoa só descreveu o pedido e aprovou cada etapa. Planejamento, modelagem no Orca e fatiamento: **Codex**. Render, animação e esta página: **Claude**. Revisão: **Codex**, **Antigravity (Gemini)** e **Qwen**.

![Cupom renderizado no Blender](../img/ex1-cupom-render.png)

*Figura 1. Cupom pronto, renderizado no Blender a partir do STL: a placa com os três furos e as marcas 1, 2 e 3 de cada folga, e os três pinos ao lado.*

![Animação: os pinos de 0,2 e 0,4 mm travam (X vermelho) e o de 0,6 mm entra (V verde)](../img/ex1-anim.gif)

*Figura 2. Animação no Blender com as malhas do cupom: o resultado que o teste procura. Qual pino entra de verdade só se sabe imprimindo.*

## Como o agente fez

O agente modelou o cupom no CAD que vem dentro do OrcaSlicer nightly (aba Design), sem outro programa de CAD. Ele conversa com o Orca pelo MCP nativo do próprio Orca, numa pasta de dados separada, por uma lista fechada de comandos (`orca_mcp_client.py`). O cliente não tem nenhum comando de impressora.

1. **Placa:** `solid_extrude` de um retângulo de 60 × 24 mm com 3 mm de altura.
2. **Furos:** três `solid_hole` passantes, de Ø 6,2, 6,4 e 6,6 mm, a 18 mm um do outro. As folgas são diametrais.
3. **Pinos:** três esboços com um círculo de Ø 6 mm cada (`sketch_create`, `sketch_draw`), extrudados 8 mm como corpos separados.
4. **Conferência:** `body_mass_properties` devolve o volume da placa furada, 4 030,28 mm³, igual à conta à mão (60 × 24 × 3 menos os três furos).
5. **Prova de que é paramétrico:** `feature_edit` muda a espessura para 4 mm (o volume vai a 5 373,71 mm³, exatamente 4/3) e volta para 3 mm.
6. **Marcas:** num plano a 2,4 mm, três cortes rasos marcam 1, 2 e 3 traços ao lado de cada furo. O volume cai 5,76 mm³, como previsto.
7. **Saída:** STEP exportado, corpos enviados à mesa, projeto salvo em 3MF.

![Cupom na aba Design do OrcaSlicer](../img/ex1-cupom-design.png)

*Figura 3. Cupom na aba Design do OrcaSlicer, criado pelos comandos do MCP: placa com os três furos e os três pinos, cada corpo com uma cor.*

## Fatiamento

Bambu Lab A1, bico 0,4 mm, PLA, camada de 0,2 mm. O agente fatiou no Orca e conferiu de novo no Bambu Studio, pela CLI, a partir do 3MF do Orca.

![Cupom fatiado no OrcaSlicer](../img/ex1-cupom-fatiado.png)

*Figura 4. Cupom fatiado no OrcaSlicer: estimativa por tipo de linha e total (4,08 g, 17 min); 40 camadas de 0,2 mm até 8 mm de altura.*

## Como rodar

Abra o Orca nightly com `--mcp-port 13629` e `--datadir <pasta-de-dados>`, num projeto vazio. O `--profile` dos scripts é essa mesma pasta de dados: é lá que o Orca grava o token do MCP. Depois:

```powershell
python examples/orca_coupon.py --profile <pasta-de-dados> --output C:\caminho\cupom
python examples/orca_complete_coupon.py --profile <pasta-de-dados> --output C:\caminho\cupom
```

O primeiro script recusa rodar se o Design não estiver vazio: ele não descarta nem fecha trabalho de ninguém.

Para conferir no Bambu Studio e renderizar (opcionais):

```powershell
python examples/compare_bambu.py --executable "C:\Program Files\Bambu Studio\bambu-studio.exe" --input <3MF salvo pelo Orca> --output C:\caminho\bambu
blender --background --python examples/render_models.py -- --output C:\caminho\render <STL do cupom>
```

## Limites e cuidados

- **As figuras e a animação são do computador:** o cupom ainda não foi impresso.
- **Depois de imprimir:** meça qual pino entra justo, com folga ou não entra, e anote a folga escolhida na seção "Adapte à sua oficina" da [skill do SolidWorks](../../skill/solidworks-agent/SKILL.md). Os próximos modelos usam esse valor.
