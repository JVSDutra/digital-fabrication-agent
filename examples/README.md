# Exemplos

🇧🇷 Português · [🇺🇸 English](README.en.md)

Os três exemplos do tutorial do [README](../README.md), executados no computador em 04/12/2026. Nada foi impresso nem fresado. Cada script grava só numa pasta nova e confere os resultados com `assert`.

| Script | Exemplo | Papel | Programa | O que faz |
|---|---|---|---|---|
| `flange_demo.py` | teste rápido | teste rápido | SolidWorks (MCP `execute_python`) | flange com equações, pino, montagem, interferência, desenho em PDF, STL/STEP |
| `orca_mcp_client.py` | 1 a 3 | apoio | OrcaSlicer nightly | cliente do MCP nativo do Orca, com lista fechada de comandos e sem operações de impressora |
| `orca_coupon.py`, `orca_complete_coupon.py` | 1 | principal | OrcaSlicer (aba Design) | cupom de folgas, edição paramétrica, marcas, fatiamento |
| `compare_bambu.py` | 1 a 3 | apoio | Bambu Studio CLI | fatia um 3MF gerado no Orca para comparar estimativas |
| `orca_example_support.py` | 2 (versão Orca) | alternativa | OrcaSlicer (aba Design) | suporte articulado com duas poses e contraprova |
| `solidworks_suporte_parametrico.py` | 2 | principal | SolidWorks (COM) | suporte com arquivo de parâmetros, mates, giro, pino retirado e duas variações |
| `make_indicator_pcb.py` | 3 | principal | Python do KiCad 10 | gera a PCB de 26 × 18 mm (trilhas a 0°/45°/90°, polaridade na serigrafia), um esquemático mínimo e o `design.json` usado pela caixa |
| `kicad_esquematico_fios.py` | 3 | principal | Python + KiCad 10 | refaz o esquemático com fios, +5V/GND e bloco de título; renomeia as redes da PCB para manter a paridade |
| `solidworks_caixa_pcb.py` | 3 | principal | SolidWorks (COM) | caixa e tampa em volta do STEP da PCB (posições do `design.json`), interferência, contraprova e 3MF |
| `bambu_fatiar_3mf.py` | 3 | principal | Bambu Studio CLI | fatia os 3MF do SolidWorks com perfis de sistema completos e a tampa virada |
| `orca_example_enclosure.py` | 3 (versão Orca) | alternativa | OrcaSlicer (aba Design) | caixa feita no CAD do Orca; superada pela do SolidWorks para placa de 2 mm |
| `cam/*.py` | 3 | principal | FlatCAM 8.991 | importação dos Gerbers, CAM com a biblioteca de `config/`, exportação rastreada e validação dos G-codes |
| `CAM FlatCAM Evo` | 3 | apoio | FlatCAM Evo 1.12 | Gerber/Excellon, geometrias, jobs CNC e oito G-codes via CLI/headless; trajetória não validada integralmente para execução |
| `cam/conferir_gcode.py` | 3 | apoio | Python 3 | confere G-codes GRBL: espera do spindle, rápidos, contorno fora da placa e skew |
| `cam/girar_face_b.py` | 3 | apoio | Python 3 | gira o G-code da face B quando a placa virada ficou torta, preservando o skew e o zero |
| `render_models.py` | apoio | apoio | Blender | render técnico e envelope de STLs |

Os parâmetros de CAM em `config/ttc450-ferramentas.json` são de uma máquina específica; meça e substitua pelos da sua.

**Papel:** *principal* é o caminho do exemplo; *alternativa* faz o mesmo em outro programa; *apoio* serve a mais de um exemplo (cliente, conferência, render).
