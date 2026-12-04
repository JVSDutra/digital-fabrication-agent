# Documentação e evidências

| Arquivo | Uso |
|---|---|
| [habilidades.html](habilidades.html) | Fonte do relatório de habilidades e do ensaio histórico |
| [habilidades-solidworks.pdf](habilidades-solidworks.pdf) | Relatório histórico distribuído com a demo |
| `img/` | Imagens demonstrativas públicas |
| [montar_pdf.py](montar_pdf.py) | Regenera imagens e relatório a partir de uma rodada; altera os arquivos desta pasta |

O relatório não é atualizado automaticamente quando a skill ou a proteção da demo muda. Para o comportamento atual e as limitações, leia o [README principal](../README.md#compatibilidade-e-evidências).

Para regenerar, use Python com `pymupdf`, `pillow` e Edge instalado, revise os caminhos e execute `python docs/montar_pdf.py <pasta-da-rodada>`. Esse comando sobrescreve as imagens e o PDF demonstrativos: preserve a cópia anterior e confira o resultado antes de propor a atualização. Nesta revisão o PDF e as imagens não foram regenerados.
