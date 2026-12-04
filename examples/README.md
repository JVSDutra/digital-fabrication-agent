# Três exemplos de fabricação digital: plano de demonstração

Os exemplos abaixo estão **planejados**, não executados. A demo `flange_demo.py` existente mantém sua evidência histórica separada.

## 1. Simples — cupom de encaixe e calibração

**Pedido:** “Crie um cupom com três folgas identificadas e prepare a impressão no perfil equilibrado.”

- Cadeia: SolidWorks → STL/3MF → OrcaSlicer, repetindo o fatiamento em Bambu Studio como comparação de compatibilidade.
- Geometria pequena: pino/rasgo, três folgas configuráveis e identificação legível; sem copiar tolerâncias de uma oficina como valor universal.
- Evidências: dimensões/unidade, volumes e três folgas, camada/orientação, estimativas e perfis resolvidos.
- Critério de sucesso: artefatos reproduzíveis e medidas digitais corretas; calibração física só depois de imprimir e medir os encaixes.

## 2. Intermediário — suporte ajustável com montagem

**Pedido:** “Projete um suporte articulado de sensor, confira a montagem e prepare as peças para impressão.”

- Cadeia: SolidWorks paramétrico + montagem → Blender para vistas técnicas → Orca/Bambu para orientação e suportes.
- Duas peças estruturais e elemento de fixação; equações dirigem medidas; verificar dois extremos de ajuste e uma contraprova de colisão.
- Evidências: dimensões, massa/volume/material, interferência e posição, escala de exportação, renders e avisos do fatiador.
- Critério de sucesso: montagem e ajuste digital demonstrados; o render não substitui interferência. Ensaio de carga/folga continua físico.

## 3. Avançado — módulo eletrônico com caixa e PCB fabricável

**Pedido:** “Prepare um módulo sensor com PCB, caixa, fixação e pacote de fabricação.”

- Cadeia: KiCad (placa pequena) → STEP para referências mecânicas → caixa/tampa no SolidWorks → Blender para documentação → fatiamento; Gerber/Excellon → FlatCAM → pré-visualização no Candle, sem corte automático.
- Compatibilizar conectores, furos, altura dos componentes e acesso de montagem; manter uma origem/unidade documentada em todas as conversões.
- Evidências: ERC/DRC e revisão elétrica, folgas eletromecânicas, interferência, perfis de impressão, origem/fresa/profundidades de CAM e manifesto de hashes.
- Critério de sucesso: pacote coerente e verificável. ERC/DRC limpos e envelope aparente não comprovam funcionamento elétrico nem segurança CNC.

## Contrato comum das demonstrações

Cada exemplo deve ter script, requisitos, parâmetros, versões, saídas, asserts/checks e relatório curto com limitações. Use somente designs genéricos publicáveis, sem dados privados de produtos/oficinas.

Impressão é uma extensão optativa após validar modelo, perfil, integração e condição da máquina. O comando explícito do operador pode autorizar o job completo; não ligar impressora/CNC como efeito de rodar os testes. Nenhum dos três exemplos inicia automaticamente hardware nesta fase de planejamento.
