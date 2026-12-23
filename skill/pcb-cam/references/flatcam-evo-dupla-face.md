# FlatCAM Evo (1.12 e 1.15): lições de placa dupla face (22 e 23/12/2026)

Aplicado numa placa de 60 × 44 mm, duas faces, furos sem metalização. Em 22/12/2026 o CAM foi gerado e conferido em arquivo; em 23/12/2026 começou a fresagem (GRBL 1.1, Candle). A correção de placa torta descrita abaixo deu certo na máquina com 1,19° e com 2,38°; a única tentativa que falhou foi por não alinhar a origem antes de cortar.

## Rodar o script com a janela aberta
`FlatCAM.exe --shellfile=<arquivo.tcl>` (sem `--headless`) executa o Tcl com a interface visível.
- Comece com `after 8000`: na abertura o programa responde "application is busy".
- Não use `new` nem `set_sys units` nesse momento (falham); confira com `get_sys units`.
- `help <comando>` imprime no console os parâmetros da versão instalada: consulte antes de escrever o script.
- Registre cada passo num log e termine com uma marca (`FIM`); o programa não fecha sozinho.

## Armadilhas
- `mirror -axis X` inverte os valores de X (virar a placa na lateral); `-axis Y` inverte Y. Sem referência, o espelho pode usar o centro do próprio objeto: use o mesmo `-box` (contorno) em todas as camadas, com a linha em X = (xmin + xmax)/2. `bounds` só dá os extremos (uma distribuição simétrica engana): confira as coordenadas de dois furos identificáveis e assimétricos no Excellon ou na tela.
- `cutout` com contorno Gerber de linha: `-margin -0.025` pôs o corte **por dentro** da placa; `-type rect` falhou ("No contour is available"). `-margin 0` cortou por fora.
- O exemplo 3 (07/12/2026, Evo) usou `-margin -0.025`: confira o contorno antes de usar aqueles G-codes.

## Ver o resultado na própria interface
Quem opera a máquina quer conferir furos, trajetórias e origem no FlatCAM, não só receber arquivos. G-code já pronto (ou corrigido) entra com `open_excellon <furos.drl> -outname furos` e `open_gcode <arquivo.nc> -outname nome`, seguidos de `plot_all` e `save_project <arquivo.FlatPrj>`. O (0,0) do FlatCAM é o zero de trabalho.
- O `.FlatPrj` do Evo 1.15 é JSON comprimido com zstd (Python 3.14 lê com `compression.zstd`).

## Se o programa fechar sozinho
Depois da atualização para a 1.15 ele passou a fechar durante o uso (23/12/2026). Log em `%APPDATA%\FlatCAM\log.txt`; nem ele nem o Visualizador de Eventos do Windows mostraram a causa. O G-code não depende do FlatCAM aberto: dá para corrigir o arquivo por script.

## Parâmetros usados (TTC450, isolação)
| V-bit 30°, ponta 0,2 | Avanço XY | Avanço Z |
|---|---|---|
| 3 flautas | F270 | F90 |
| 1 flauta | F90 (1/3) | medir antes de usar |

Z −0,54 dá 0,49 mm de largura de corte. São os valores de 22 e 23/12/2026; confira a ponta montada, pois bibliotecas mais antigas usam ponta 0,1 mm e outra profundidade. O nome do arquivo diz operação, ferramenta, espelhamento, giro e skew, por exemplo `B1_isolacao_B_Cu_vbit30_ponta0.2_3flautas_espelhado_giro2.38ccw_skew1.4.nc`.

## Espera do spindle
Todo job espera 1 s: `cncjob ... -dwelltime 1` e `drillcncjob ... -dwell 1 -dwelltime 1`, com `-pp GRBL_11`. O arquivo deve ter `G4 P1.0` depois do `M03` (em GRBL o P é em segundos).

## Dupla face sem metalização
1. Origem (0,0) no canto inferior esquerdo da placa, nas duas faces.
2. Face A: furos, depois isolação de F.Cu.
3. Vire na lateral. Face B: isolação de B.Cu espelhado e, por último, o contorno.
4. Alinhe por dois furos distantes da própria placa (ex.: pads de conectores). Coordenada na face B = (largura − X, Y). Leve a ponta a um, sem cortar, e atribua a ele a sua coordenada de trabalho, **não** zero: `G92 X<(largura − X) + Y·tan(skew)> Y<Y>`. Confira no outro.

## Skew (esquadro entre os eixos)
- Meça, não presuma. Alinhe por dois furos de uma mesma linha e vá a um furo de outra linha distante: `skew = atan(erro em X / distância em Y)`. A 37 mm, 1,4° são 0,9 mm.
- A correção aparece **somente na face B** (espelhada), junto com o contorno. Aplique em cópia e confira o sinal no G-code.
- Numa TTC450, arquivos de 02 a 04/09/2026 tinham +1,4° na face B; os posteriores a 09/09/2026 não tinham nenhum. Não reutilize o valor sem medir.
- Aplicar duas vezes dobra o erro (um contorno antigo saiu com 2,8°).

## Placa torta depois de virar
**Antes de cortar, alinhe a origem** (`G92` no furo pivô) e confira num segundo furo. Sem isso o corte sai errado mesmo com o ângulo certo.

1. Faça o `G92` num furo (o pivô) como no passo 4 acima e leve a ponta, sem cortar, à coordenada de um segundo furo **da mesma linha horizontal** (mesmo Y), distante. Assim o skew, que só mexe em X, não se mistura com o giro.
2. Meça em Y o desvio entre o furo e a ponta e calcule `ângulo = atan(desvio / distância em X entre os furos)`. Com o segundo furo à **esquerda** do pivô: furo acima da ponta = placa girada no sentido horário; furo abaixo = anti-horário (à direita, inverte). Casos reais: 1,1 em 52,8 mm = 1,19° (horário); 2,2 em 52,9 mm = 2,38° (anti-horário).
3. No G-code original: tire o skew, gire em torno do furo de zero e reaplique o skew. Use `examples/cam/girar_face_b.py`: `--desvio`, `--distancia`, `--sentido`, `--pivo`, `--skew`.
4. O `G92` do furo de zero não muda. Antes de cortar, confira os outros furos nas coordenadas novas; se o desvio dobrar, o sentido está invertido.
5. Os limites do corte mudam e podem ficar mais negativos (num caso, Y −3,18): confira placa virgem, grampos e curso.
6. O ângulo vale para aquela fixação. Cada placa parte do arquivo original, nunca de um já girado.

## Recuperar o zero após reset (Candle / GRBL 1.1)
Só vale se **tudo** isto for verdade: a posição anotada é a de trabalho (`WPos`, não `MPos`), em mm; o zero era do `G54` (ou um `G92` sobre ele); a máquina não andou, não fez homing (`$H`) nem perdeu passos desde então. Uma foto com status `Run` não garante a posição final. Só destrave com `$X` se a causa do alarme for conhecida: depois de fim de curso ou reset com a máquina em movimento a posição pode ter se perdido. Na dúvida, não use a receita: referencie a máquina e a peça de novo (num furo conhecido). Spindle parado, uma linha por vez:

```
G21 G90 G54
G92.1
G10 L20 P1 X<x anterior> Y<y anterior> Z<z anterior + o que a fresa subiu depois>
```

Nada se move. `G92.1` apaga o offset temporário e `G10 L20 P1` **sobrescreve o `G54` salvo**. Exemplo: anotado Z −0,128 e subiu 2 mm depois → `Z1.872`. Confira que o Candle mostra esses valores em `WPos` e que há folga para subir; só então:

```
G0 Z5
G0 X0 Y0
```

Nunca "volte ao zero" com `-Z`. Confira a posição num furo conhecido antes de retomar.

## Entrega
- Diga o que foi simulado ou só conferido em arquivo.
- Mensagem enviada por um agente se identifica como agente.
- Git guarda fontes, scripts e instruções; Gerbers, G-code e `.FlatPrj` de cada versão ficam no armazenamento de arquivos do projeto, e a versão precisa bater entre os dois.

## Antes de cortar
`python examples/cam/conferir_gcode.py <pasta> --largura <L> --altura <A> --skew <graus>` (antes de girar): pausa do spindle, rápidos com a ferramenta abaixada, contorno fora da placa e skew presente nos cortes. Não substitui ensaio em vazio.
