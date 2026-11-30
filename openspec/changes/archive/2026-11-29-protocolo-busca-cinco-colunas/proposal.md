# Proposal

## Why

A tabela de expressões do protocolo mistura a composição das expressões com uma "Função
protocolar" resumida e empurra a explicação operacional para notas longas (`N1`–`N4`). Ela
não mostra, numa leitura só, onde cada expressão é executada nem o que se faz com o
resultado. Além disso, o limiar de decisão da EB4 (`< 5%` / `> 15%`) está no protocolo,
embora seja um parâmetro ajustável do projeto, e o nome `protocolo_geral.md` não distingue
este protocolo do de análise.

## What Changes

- Renomear `docs/protocolo_geral.md` para `docs/protocolo_busca.md`, com o título
  `# Protocolo de busca`; atualizar a chave `protocolo`, as remissões e a skill que cita o
  arquivo.
- Substituir a tabela de expressões por cinco colunas: `ID`, `Expressão`, `Finalidade`,
  `Execução` e `Uso dos resultados`.
- Substituir `### Notas explicativas` por `### Notas operacionais`, uma tabela curta de
  explicação (EB1–EB3, EB4 e EB5), sem itens `- Nn —` e sem referências `(Nn)`.
- Retirar o limiar `< 5%` / `> 15%` do protocolo: a regra de decisão passa ao comentário de
  `[padroes] sensibilidade` no `config.toml`, e a linha da EB5 apenas remete a essa chave.
- **BREAKING** para o leitor: o cabeçalho da tabela de expressões deixa de ser
  `ID | Expressão de busca | Função protocolar`; a gramática, o leitor e o autoteste passam
  a exigir as cinco colunas e a não extrair faixa de sensibilidade das notas.
- A faixa de sensibilidade passa a vir de `padroes.sensibilidade`, com origem
  `padrão (config.toml)`.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `leitura-do-protocolo`: cabeçalho de cinco colunas; "Notas operacionais" como seção humana,
  sem função de leitura; faixa de sensibilidade vinda de `padroes.sensibilidade`; ajuste dos
  cenários de coerência e de autoteste que hoje exigem a faixa nas notas.
- `interface-de-comando`: o protocolo do projeto passa a ser `docs/protocolo_busca.md`.

## Impact

- Documento e remissões: `docs/protocolo_geral.md` → `docs/protocolo_busca.md`; `README.md`,
  `docs/procedimentos.md`, `docs/informacoes_gerais.md`,
  `.agents/skills/destacar-termos-da-questao/SKILL.md` e `data/pendencias.json`.
- Configuração: `config.toml` (chave `protocolo`; comentário e valor de
  `padroes.sensibilidade`).
- Código: `src/rsl/gramatica.py`, `src/rsl/leitura.py` e
  `src/rsl/autoteste/protocolo.py`.
- Fora de escopo: as changes arquivadas mantêm o nome antigo; nenhum procedimento de busca
  de base é editado.
