## Why

Cada script trata de um jeito a cópia da exportação: `indicadores medir` não baixa a ausente,
outros leem sem conferir, e quem nem a lê a acusa ausente. As specs se contradizem.

## What Changes

- Um só ponto lê toda exportação, em todos os scripts: primeiro pergunta ao Zotero se há
  versão mais atual; mais nova ou ausente, baixa; igual, usa o cache.
- Zotero sem resposta, em qualquer modo: presente não verificada, ausente é defasagem; sem
  novo pedido após a primeira falha.
- `--copia`: sem rede; presente lida como está, ausente é defasagem.
- Comando que não lê exportação não acessa o Zotero por ela nem a acusa ausente.
- Comando corretor com base, expressão e execução.

## Fora de escopo

- Sementes (instantâneo e leitura viva).
- Opção `--rebaixar` em comandos que não leem exportação.

## Capabilities

### New Capabilities

### Modified Capabilities
- `acesso-ao-zotero`: ponto único da leitura.
- `vigencia-das-execucoes`: defasagem só da lida e não obtida.
- `registro-das-execucoes`: sem cache e sem Zotero, não DADOS.
- `cache-local`: execuções fora do modo cache.
- `relatorio-de-indicadores`: `--copia` sem rede.

## Impact

`busca/registro.py`, `busca/copias.py`, `Busca`, comandos que leem exportação, autoteste,
`README.md`, skill `avaliar-busca`.
