# Proposal

## Why

O fluxo de busca tem oito passos: adaptador por base, sondagens manuais, informe dos
resultados, ajuste dos parâmetros, geração das strings e expressões, execução pelo
pesquisador, importação dos resultados e indicadores. Mas os comandos estão espalhados em
cinco grupos (`procedimentos`, `sondagens`, `busca`, `aderencia`, `conferencia`), e as skills
são oito (`gerar-procedimento-de-busca`, `declarar-flexao-por-base`,
`executar-sondagens-de-sintaxe`, `executar-expressoes-de-busca`,
`testar-aderencia-das-expressoes`, `avaliar-resultados-da-busca`,
`elaborar-expressoes-de-busca`, `gerar-strings-de-busca`). Isso não corresponde aos passos. O
mesmo passo aparece em duas skills, e o roteiro de uma sondagem sai de
`procedimentos gerar --sondagem`, enquanto o registro dela sai de `sondagens registrar`.

Esta é a segunda das três changes da reestruturação do processo de busca (decisões de
2026-12-01). Ela parte da pasta por base criada por `buscas-por-base`, que precisa estar
implementada antes, e prepara `relatorio-de-indicadores`.

## What Changes

- **BREAKING — comandos dos passos 1 a 7 no grupo `busca`**, sem nome antigo aceito
  (mesma regra de `namespace-de-comandos-e-skills`: o nome antigo sai com USO, sem tabela de
  correspondência):
  - `procedimentos iniciar <sigla>` → `busca iniciar <sigla>` (passo 1);
  - `procedimentos gerar [<sigla>] [--gravar]` → `busca gerar [<sigla>] [--gravar]`
    (passo 5);
  - `procedimentos gerar <sigla> --sondagem SDn` e `sondagens registrar <sigla> <SDn> ...` →
    `busca sondar <sigla> <SDn>`: sem `--retorno`, imprime o roteiro com o resultado vigente
    e não grava; com `--retorno`, registra (passos 2 e 3);
  - `busca registrar` → `busca importar` (passo 7), com os mesmos argumentos e efeitos;
  - `busca obter`, `busca deduplicar` e `busca derivar` continuam;
  - os grupos `procedimentos` e `sondagens` deixam de existir.
- **Comandos de medição continuam onde estão.** `aderencia` (`ensaiar`, `medir`,
  `diagnosticar`) e `conferencia` (`fidelidade`, `sensibilidade`, `simular`) são instrumentos
  dos indicadores. `relatorio-de-indicadores` os reúne num relatório, sem renomeá-los.
- **BREAKING — skills do fluxo de busca reagrupadas por passo**, de seis em quatro:
  - `adaptar-base` (passos 1, 4 e 5): absorve `gerar-procedimento-de-busca` e
    `declarar-flexao-por-base`. Cobre a leitura da documentação da base, a escolha das
    capacidades e da estratégia, o julgamento do ensaio de `busca gerar` e a flexão por base;
  - `sondar-base` (passos 2 e 3): substitui `executar-sondagens-de-sintaxe`. Cobre o desenho
    do roteiro, a interpretação da leitura e o registro;
  - `executar-busca` (passos 6 e 7): substitui `executar-expressoes-de-busca`. Cobre a execução
    sob as regras de acesso, a exportação, a importação e a deduplicação;
  - `avaliar-busca` (passo 8): absorve `testar-aderencia-das-expressoes` e
    `avaliar-resultados-da-busca`.
  As skills antigas são retiradas, e cada uma tem o conteúdo levado à nova, não apagado.
- **Skills de construção do protocolo não mudam.** `elaborar-expressoes-de-busca` e
  `gerar-strings-de-busca` atuam antes do fluxo, sobre o protocolo, de onde vêm as STRs e
  expressões de referência.
- **Guia e catálogo.** Os passos de M3/E1 e E2 do `docs/procedimentos.md` passam a citar os
  comandos e as skills novos, com os papéis `principal`/`subordinada` revistos, e o catálogo
  se regenera.

- **Lista canônica completada.** `aderencia diagnosticar` e `conferencia simular`, que já
  existem no parser, entram na lista de "Ponto de entrada único", de onde faltavam.
- **Marcador do bloco de resultados renomeado.** O marcador do `sondagens.toml` cita o
  comando que grava o bloco; passa a citar `busca sondar`, e os arquivos que têm o bloco são
  migrados no mesmo commit (ver `design.md`, D7).

O que a change **não** faz:

- não muda o comportamento de nenhum comando, além do nome e da junção do roteiro com o
  registro em `busca sondar`;
- não altera a forma dos arquivos da pasta da base, além do texto do marcador do bloco de
  resultados, nem o motor, nem o relatório de indicadores;
- não aceita os nomes antigos como alias, nem mesmo temporariamente.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `interface-de-comando`: lista canônica de subcomandos; grupos `procedimentos` e `sondagens`
  retirados; `busca iniciar`, `busca gerar`, `busca sondar` e `busca importar`; os quatro
  nomes retirados entram em "Nomes antigos recusados".
- `sondagens-por-base`: o roteiro de uma sondagem e o registro do resultado passam a
  `busca sondar`; a remissão da tabela das sondagens registradas aponta o comando novo.
- `geracao-dos-procedimentos`: o procedimento é gerado por `busca gerar`.
- `pasta-de-busca-por-base` e `estado-calculado-da-sintaxe`, e os requisitos que
  `buscas-por-base` acrescenta a `sondagens-por-base`: o início da pasta é `busca iniciar` e
  o registro é `busca sondar` (ver `design.md`, D5).
- `fonte-do-procedimento`, `flexao-dos-termos`, `leitura-do-protocolo`,
  `gramatica-do-protocolo`: as remissões a `procedimentos gerar` passam a `busca gerar`.
- `registro-das-execucoes` e `derivacao-das-expressoes`: `busca registrar` passa a
  `busca importar`.
- `catalogo-de-apoio`: os cenários que nomeiam as skills e os comandos retirados.
- `analise-da-sensibilidade`, `anatomia-da-perda`: sem mudança (os comandos `aderencia` e
  `conferencia` continuam).

## Impact

- Código: `src/rsl/__main__.py` (parser), os módulos que imprimem o nome do comando como
  correção (`procedimentos.py`, `sondagens.py`, `fonte.py`, `dados.py`, `busca/registro.py`,
  `avaliacao/registro.py`), `gramatica.py` (marcador, avisos e modelos), `catalogo.py` e o
  autoteste.
- Dados: a linha do marcador nos `sondagens.toml` com bloco de resultados; os cabeçalhos e a
  prosa dos arquivos editáveis de `buscas/<sigla>/`; os comentários do `config.toml`; e o
  `procedimento.md` de cada base, regenerado.
- Skills: quatro pastas novas em `.agents/skills/` e seis retiradas.
- Documentos: `README.md`, `docs/procedimentos.md` (guia e bloco gerado do catálogo),
  `docs/avaliacao.toml` (verificações que citam comando, se houver; a alteração é proposta
  ao pesquisador) e `data/pendencias.json` (ações sugeridas que citam os comandos antigos).
- Depende de `buscas-por-base` implementada. As changes arquivadas e `data/historico.md`
  mantêm os nomes antigos, porque registram o que valia na data.
