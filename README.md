# solidworks-agent

**Automação paramétrica com conferência geométrica na sua sessão do SolidWorks**

![Windows](https://img.shields.io/badge/plataforma-Windows-blue)
![Python](https://img.shields.io/badge/Python-3.12-blue)
![Licença](https://img.shields.io/badge/licen%C3%A7a-MIT-green)

Um agente de IA (Claude Code, Codex ou outro compatível com MCP) que opera o **SolidWorks aberto na sua máquina**. Ele modela peças, monta conjuntos, dirige medidas por equações, confere massa e interferência e exporta STL, STEP e PDF. Tudo é feito pela API oficial do SolidWorks, com conferência numérica a cada passo.

> *English summary:* an AI-agent skill + tested example for driving a running SolidWorks instance through a local MCP server (COM API): parametric parts, assemblies, interference checks, drawings and exports. Docs are in Portuguese; code comments too.

📄 **[Habilidades e teste completo (PDF)](docs/habilidades-solidworks.pdf)**

[Visão geral](#o-que-tem-aqui) · [Arquitetura](#como-funciona) · [Instalação](#instalação) · [Evidências](#compatibilidade-e-evidências) · [Segurança](#limites-e-segurança) · [Documentação](docs/README.md)

| Flange paramétrica | Montagem com pino | Folha de desenho |
|---|---|---|
| ![flange](docs/img/flange.png) | ![conjunto](docs/img/conjunto.png) | ![desenho](docs/img/desenho.png) |

## O que tem aqui

| Pasta | Conteúdo |
|---|---|
| `skill/solidworks-agent/SKILL.md` | A skill: fluxo de trabalho, regras de segurança, o que adaptar à sua oficina e as **lições** (contornos testados para as armadilhas da API). |
| `examples/flange_demo.py` | Demo de ponta a ponta. Faz uma flange com 8 features, equações, material, um pino por revolução, a montagem com checagem de interferência (com contraprova), o desenho em PDF e os arquivos STL e STEP. Cada etapa tem `assert`. |
| `docs/` | O PDF de habilidades, o HTML de origem e `montar_pdf.py`, que o regenera a partir das saídas da demo. |
| `AGENTS.md` | Instruções para contribuir neste repositório, sem configurar ou operar automaticamente o SolidWorks. |

O servidor MCP **não** está neste repositório. Ele é o [alisamsam/solidworks-mcp](https://github.com/alisamsam/solidworks-mcp) (MIT, de Samsaam Ali Baig).

## Como funciona

```
Agente de IA ──► Skill (regras + lições) ──► Servidor MCP local ──► API COM (pywin32) ──► SolidWorks aberto
```

As ferramentas prontas do MCP cobrem o básico: sketch, extrusão, corte e salvar. Para o resto, o agente usa `execute_python`, que roda Python dentro do servidor com a variável `sw` (o SolidWorks) e acesso à API completa. A tabela de habilidades no PDF mostra o que funcionou direto e o que precisou de contorno no teste de 04/12/2026, no SOLIDWORKS 2025 (33.1.2).

## Compatibilidade e evidências

| Componente | Evidência | Limite |
|---|---|---|
| Geometria da demo | Registro histórico de 04/12/2026, SolidWorks 2025 (33.1.2), Python 3.12 | Não é certificação para fabricação nem teste de outras versões |
| Servidor externo | Revisão observada em 04/12/2026: `ee8f42a1a919af5e0fa8d1dcd24270c9983ce027`; licença MIT conferida no upstream | O registro histórico não preservou a revisão e todas as versões de dependências usadas no ensaio |
| MCP Python | Série `mcp>=1,<2` usada nas instruções locais | Intervalo não é lockfile; não garante reprodução byte a byte |
| Proteção de saída da demo | Pasta nova obrigatória, caminho absoluto; verificação isolada sem COM | Geometria não reexecutada após a mudança da proteção |

O README upstream consultado lista 22 ferramentas, enquanto instalações locais podem expor outro catálogo. Confira as ferramentas realmente disponíveis; quantidade não demonstra compatibilidade. Registre revisão do servidor, `pip freeze`, versão do SolidWorks e resultados da demo em cada regressão.

## Instalação

**Requisitos:**
- Windows 10 ou 11;
- SolidWorks instalado e licenciado (testado no 2025);
- Python 3.12;
- um agente com suporte a MCP (testado no Claude Code).

### 1. Servidor MCP

```powershell
git clone https://github.com/alisamsam/solidworks-mcp C:\mcps\solidworks-mcp
cd C:\mcps\solidworks-mcp
git checkout ee8f42a1a919af5e0fa8d1dcd24270c9983ce027
py -3.12 -m venv .venv
.\.venv\Scripts\pip install "mcp>=1.0.0,<2" pywin32 python-dotenv
```

A revisão fixada é a observada na auditoria, não uma alegação de novo ensaio no SolidWorks. Leia o código antes de registrar o servidor. A série `mcp<2` é a referência histórica; a versão 2 do SDK não foi testada. Para reprodução, guarde também `git rev-parse HEAD` e `.\.venv\Scripts\pip freeze` junto ao relatório local da rodada.

### 2. Registrar no agente

**Claude Code:**
```powershell
claude mcp add solidworks --scope user -- C:\mcps\solidworks-mcp\.venv\Scripts\python.exe C:\mcps\solidworks-mcp\solidworks_mcp_server.py
```

**Codex** (`~/.codex/config.toml`):
```toml
[mcp_servers.solidworks]
command = 'C:\mcps\solidworks-mcp\.venv\Scripts\python.exe'
args = ['C:\mcps\solidworks-mcp\solidworks_mcp_server.py']
```

### 3. Instalar a skill

Copie `skill/solidworks-agent/` para a pasta de skills do seu agente. No Claude Code, a pasta é `%USERPROFILE%\.claude\skills\solidworks-agent\`.

### 4. Testar

1. Abra o SolidWorks.
2. Resolva com o operador qualquer conflito de documentos já abertos com nomes da demo. O script não fecha seus documentos.
3. Revise e aprove o código exato. Por padrão ele cria uma pasta única na área temporária; opcionalmente defina `SOLIDWORKS_DEMO_OUT` no contexto Python do servidor para um caminho absoluto **que ainda não exista**. Uma variável definida só no terminal não altera o ambiente de um servidor que já está rodando.
4. Peça ao agente:

> Conecte no SolidWorks, apresente o conteúdo de `examples/flange_demo.py` para aprovação e, depois do OK, execute-o com `exec(open(r"<caminho>\flange_demo.py", encoding="utf-8").read(), globals())`. Informe a pasta da nova rodada.

Se tudo estiver certo, a saída termina em `ok: tudo gerado em ...`. Os arquivos gerados são:
- a peça, o pino, a montagem e o desenho;
- `saidas/`: STL, STEP e PDF;
- `prints/`: PNG.

Reutilizar uma pasta existente causa `FileExistsError` antes das operações COM, inclusive se a rodada anterior falhou. Escolha outra pasta; não apague resultados para contornar a proteção. Execute sem otimização Python (`-O`), pois as conferências geométricas usam `assert`.

Para refazer o PDF de habilidades com as suas saídas, rode `python docs/montar_pdf.py <OUT>`. Ele usa o Edge para imprimir e precisa de `pymupdf` e `pillow`.

## Como adaptar às suas necessidades

- **Oficina:** edite a seção "Adapte à sua oficina" da skill: tolerâncias da sua impressora ou CNC, pastas, versão e o que nunca vai para o Git.
- **Templates e idioma:** o agente usa os templates padrão do seu SolidWorks (*Opções > Locais de arquivos*), em qualquer idioma.
- **Lições novas:** quando o agente achar um contorno, peça para ele acrescentar à seção "Lições" com o motivo. É isso que faz o próximo uso sair certo de primeira.
- **Seus próprios modelos:** copie `flange_demo.py` como ponto de partida. Os helpers de sketch na face, corte, transformação e interferência já estão lá.
- **Regressão:** depois de atualizar o SolidWorks ou o servidor MCP, rode a demo. Um `assert` que falha mostra o que mudou.

## Limites e segurança

- `execute_python` roda **qualquer código** com as suas permissões. Revise e aprove o trecho exato antes de executá-lo. Um servidor MCP local não é isolado pelo protocolo; a proteção da demo cobre sua pasta de saída, não outras ferramentas do servidor.
- A API COM atende um pedido por vez. Use **um agente por vez** no SolidWorks.
- Diálogos modais (Equations, avisos) travam a API. Feche-os antes.
- As ferramentas `draw_*` criam geometria **sem cota**. Quem precisa de cota no desenho deve cotar o sketch pela API ou usar equações.
- **Nada vai para fabricação** sem conferência dimensional e aprovação de uma pessoa.

Confira requisitos, unidades (a API usa metros internamente; a demo converte milímetros), volume, altura, material e interferência. A demo inclui uma contraprova com interferência proposital. Uma captura de tela complementa essas medidas; não substitui testes nem avaliação física do material.

Os modelos nativos e arquivos de fabricação gerados ficam fora do Git. As imagens e o PDF pequenos já presentes em `docs/` são material demonstrativo público; dados de clientes e projetos privados não devem ser usados para regenerá-los.

## Problemas conhecidos nas ferramentas prontas do servidor MCP

| Ferramenta | Sintoma | Contorno (na skill) |
|---|---|---|
| `create_new_part` | `swFileLoadError` | `NewDocument` com o template padrão do usuário |
| `create_sketch` | "Could not select Top Plane" com template em português | Selecionar o 1º `RefPlane` da árvore |
| `draw_line` + `draw_arc` | Pontas não fundidas, perfil aberto, o corte falha | `CreateSketchSlot` e conferência de `IsClosed` |
| `fillet_edges` | A seleção feita antes, em outra chamada, se perde | Selecionar e criar a feature na mesma `execute_python` |
| `list_features` | Lista só o 1º item | Percorrer `FirstFeature` / `GetNextFeature` |

Se você corrigir algum desses no servidor, mande para o [projeto original](https://github.com/alisamsam/solidworks-mcp).

## Licença

MIT (veja `LICENSE`). SolidWorks é marca registrada da Dassault Systèmes; este projeto não tem relação com a empresa.

## Histórico

- **04/12/2026:** publicação inicial da skill e demo; revisão de documentação, aprovação de código e proteção de saída. A alteração de proteção recebeu verificações isoladas; o teste geométrico completo continua sendo o registro histórico indicado acima.
