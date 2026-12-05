# Exemplo 2: suporte articulado paramétrico no SolidWorks

[← Voltar ao README](../../README.md) · [🇺🇸 English](02-suporte-solidworks.en.md)

| | |
|---|---|
| **O que é** | Base, braço e pino que giram e se desmontam como na peça real. As medidas principais ficam num único arquivo de parâmetros: muda um valor e as três peças acompanham. |
| **Programas** | SolidWorks 2025 (API COM, pelo MCP ou por script) |
| **Nível** | Intermediário |
| **Script** | [`solidworks_suporte_parametrico.py`](../../examples/solidworks_suporte_parametrico.py); alternativa sem SolidWorks, no CAD do Orca: [`orca_example_support.py`](../../examples/orca_example_support.py) |

> **100% feito por agentes de IA**, operando os programas no computador; a pessoa só descreveu o pedido e aprovou cada etapa. Planejamento, peças, montagem e variações no SolidWorks: **Codex** e **Claude**. Render, animação e esta página: **Claude**. Revisão: **Codex**, **Antigravity (Gemini)** e **Qwen**.

![Braço girado 45 graus](../img/ex2-braco-45.png)

*Figura 1. Braço girado 45° em torno do pino; interferência 0. A vista isométrica do SolidWorks deixa a placa da base em pé.*

![Animação: suporte preso na parede, com uma luminária na ponta do braço girando no pino](../img/ex2-anim.gif)

*Figura 2. Aplicação simplificada no Blender: a base presa na parede e o braço, com uma luminária na ponta, girando no pino. Malhas exportadas da montagem do SolidWorks.*

## Como o agente fez

1. Criou as três peças, a montagem e o arquivo `parametros-compartilhados.txt`, ligado às equações de cada peça.
2. Ligou cada cota do esboço a uma variável.
3. Montou com mates que deixam o braço girar e o pino deslizar.
4. Conferiu volumes e interferência a 0° e 45°, mudou dois parâmetros e conferiu de novo.
5. Exportou STL e STEP.

### Parâmetros

```
"Diametro_Pino" = 6
"Folga_Diametral" = 0.4
"Comprimento_Braco" = 43
"Recuo_Furos_Sensor" = 13
"Diametro_Furo" = "Diametro_Pino" + "Folga_Diametral"
"Posicao_Furos_Sensor" = "Comprimento_Braco" - "Recuo_Furos_Sensor"
```

No SolidWorks, *Ferramentas › Equações* mostra as variáveis vindas do arquivo (ícone de link). O link guarda o caminho absoluto do arquivo: se mover a pasta, refaça o link. A atualização foi testada pelo comando de reler o arquivo externo, não fechando e reabrindo o SolidWorks.

![Janela de equações do braço no SolidWorks](../img/ex2-equacoes.png)

*Figura 3. Equações do braço. As variáveis globais (cinza, com a caixa de link marcada) vêm do arquivo; as de baixo ligam cada cota a uma variável: `D1@Sketch1` é o comprimento do braço, `D1@Sketch2` o furo do pivô, `D1/D3@Sketch3` a posição dos furos do sensor.*

### Mates

O braço é concêntrico ao pino e fica livre para girar; há 1 mm de distância entre braço e orelha; o pino desliza no eixo. Dá para girar o braço e retirar o pino arrastando com o mouse.

![Pino retirado do conjunto](../img/ex2-pino-retirado.png)

*Figura 4. Pino deslizado para fora pelo mate concêntrico; o braço continua alinhado ao furo.*

### Duas mudanças, um valor cada

| Mudança no arquivo | O que acompanha sozinho | Conferência |
|---|---|---|
| `Diametro_Pino` 6 → 8 | furos do pivô de Ø 6,4 para Ø 8,4 na base e no braço | volumes recalculados; interferência 0 |
| `Comprimento_Braco` 43 → 58 | furos do sensor andam para a ponta (y 30 → 45) | volume do braço 6 483,48 mm³ |

| Pino Ø 8 | Braço 58 mm |
|---|---|
| ![Variação com pino de 8 mm](../img/ex2-pino-8.png) | ![Variação com braço de 58 mm](../img/ex2-braco-58.png) |
| *Figura 5. `Diametro_Pino` = 8: os furos da base e do braço passam a Ø 8,4 sozinhos.* | *Figura 6. `Comprimento_Braco` = 58: o braço cresce 15 mm e os furos do sensor acompanham.* |

## Como rodar

Com o SolidWorks aberto:

```powershell
python examples/solidworks_suporte_parametrico.py C:\caminho\pasta-nova
```

A pasta não pode existir: o script recusa sobrescrever.

## Limites e cuidados

- **Sem batente no giro:** com a base apoiada na mesa, a ponta do braço toca a mesa por volta de 20°, e a face de baixo encosta na borda da base por volta de 23°. Esses ângulos são contas pela geometria; a interferência foi conferida só a 0° e a 45°.
- **Pino sem trava:** cai se a peça virar.
- **Furo horizontal:** sai ovalado em FDM. Use furo em gota ou alargue depois de imprimir.
- **Pino Ø 8:** sobra só 0,8 mm de parede em volta do furo do braço. Para pinos maiores, aumente também a cabeça do braço.
