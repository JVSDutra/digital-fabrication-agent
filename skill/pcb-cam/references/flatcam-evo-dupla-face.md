# FlatCAM Evo 1.12: lições de placa dupla face (22/12/2026)

Aplicado numa placa de 60 × 44 mm, duas faces, furos sem metalização. CAM gerado e conferido em arquivo; **ainda não fresado**.

## Rodar o script com a janela aberta
`FlatCAM.exe --shellfile=<arquivo.tcl>` (sem `--headless`) executa o Tcl com a interface visível.
- Comece com `after 8000`: na abertura o programa responde "application is busy".
- Não use `new` nem `set_sys units` nesse momento (falham); confira com `get_sys units`.
- `help <comando>` imprime no console os parâmetros da versão instalada: consulte antes de escrever o script.
- Registre cada passo num log e termine com uma marca (`FIM`); o programa não fecha sozinho.

## Armadilhas
- `mirror -axis X` inverte os valores de X (virar a placa na lateral); `-axis Y` inverte Y. Confira pelos `bounds` de um Excellon espelhado.
- `cutout` com contorno Gerber de linha: `-margin -0.025` pôs o corte **por dentro** da placa; `-type rect` falhou ("No contour is available"). `-margin 0` cortou por fora.
- O exemplo 3 (07/12/2026, Evo) usou `-margin -0.025`: confira o contorno antes de usar aqueles G-codes.

## Espera do spindle
Todo job espera 1 s: `cncjob ... -dwelltime 1` e `drillcncjob ... -dwell 1 -dwelltime 1`, com `-pp GRBL_11`. O arquivo deve ter `G4 P1.0` depois do `M03` (em GRBL o P é em segundos).

## Dupla face sem metalização
1. Origem (0,0) no canto inferior esquerdo da placa, nas duas faces.
2. Face A: furos, depois isolação de F.Cu.
3. Vire na lateral. Face B: isolação de B.Cu espelhado e, por último, o contorno.
4. Alinhe por dois furos distantes da própria placa (ex.: pads de conectores). Coordenada na face B = (largura − X, Y). Leve a ponta a um, defina a posição e confira no outro.

## Skew (esquadro entre os eixos)
- Meça, não presuma. Alinhe por dois furos de uma mesma linha e vá a um furo de outra linha distante: `skew = atan(erro em X / distância em Y)`. A 37 mm, 1,4° são 0,9 mm.
- A correção aparece **somente na face B** (espelhada), junto com o contorno. Aplique em cópia e confira o sinal no G-code.
- Numa TTC450, arquivos de 02 a 04/09/2026 tinham +1,4° na face B; os posteriores a 09/09/2026 não tinham nenhum. Não reutilize o valor sem medir.
- Aplicar duas vezes dobra o erro (um contorno antigo saiu com 2,8°).

## Antes de cortar
`python examples/cam/conferir_gcode.py <pasta> --largura <L> --altura <A>`: pausa do spindle, rápidos com a ferramenta abaixada, contorno fora da placa e skew presente nos cortes. Não substitui ensaio em vazio.
