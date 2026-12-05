# Contribuição no Digital Fabrication Agent

- Este repositório público contém skills de fabricação digital, uma demo SolidWorks e documentação. Aplicativos e servidores MCP são dependências externas; um procedimento documentado não implica integração testada.
- Preserve os diretórios e nomes das skills existentes para consumidores versionados. Mudanças incompatíveis precisam de migração explícita; as adaptações de cada oficina pertencem ao repositório consumidor.
- Leia `README.md` e `skill/solidworks-agent/SKILL.md` antes de alterar o fluxo de operação. Não opere SolidWorks como consequência implícita de editar documentação ou revisar código.
- Preserve a fronteira pública: não introduza caminhos pessoais, credenciais, dados de clientes ou links de workspaces privados.
- Alterações de scripts exigem conferência de sintaxe e dos riscos alterados. Testar a proteção de saída sem COM não demonstra que a modelagem funciona; registre os dois resultados separadamente.
- Não remova a guarda de pasta nova nem execute com `-O`. Não feche ou descarte documentos do operador para fazer a demo passar.
- Binários de CAD e saídas das novas rodadas ficam fora do Git. As imagens e o PDF demonstrativos existentes só devem mudar quando houver pedido e evidências adequadas.
- **Documentação em dois idiomas:** `README.md`, `examples/README.md` e as páginas de `docs/exemplos/` têm versão em inglês (`*.en.md`). Toda mudança em uma versão atualiza a outra no mesmo commit, com o mesmo conteúdo, números e imagens. O título em português leva os dois nomes; o em inglês, só "Digital Fabrication Agent". As skills ficam só em português.
- Não declare suporte a versões de aplicativo, servidor ou biblioteca que não foram testadas. Referencie versão e data nas lições de compatibilidade.
