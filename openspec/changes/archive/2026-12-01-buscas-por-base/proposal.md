# Proposal

## Why

A fonte do procedimento de busca de cada base é um único TOML, de 600 a 1.200 linhas, que mistura
quatro naturezas: o que a base **faz** (sintaxe, capacidades), o **roteiro** das sondagens,
o que **decidimos** fazer nela (critérios, cobertura, composição, execução) e prosa. O
resultado de cada sondagem fica noutro arquivo (`data/sondagens.json`) e precisa ser levado
à fonte à mão: `sondagens registrar` imprime "a mudança a aplicar" e `dados conferir` reprova
até alguém aplicá-la. A situação do elemento e o estado da capacidade são transcritos, e a
transcrição já diverge: na fonte vigente, capacidades declaradas `medido` (frase, número e
execução da BRAPCI; número da ERIC) não têm resultado de sondagem que as sustente, e a
conferência não reprova.

Esta é a primeira das três changes da reestruturação do processo de busca (decisões tomadas
com o pesquisador em 2026-12-01); as seguintes, `superficie-da-busca` (comandos e skills) e
`relatorio-de-indicadores`, partem dos arquivos que esta cria.

## What Changes

- **BREAKING — pasta por base.** Cada base passa a ter a pasta `buscas/<sigla>/`, localizada
  pela nova chave `[documentos] buscas` (padrão com `{sigla}`), com quatro arquivos de nome
  fixo:
  - `adaptador.toml` — o que a base faz: elementos de sintaxe, regras de montagem,
    capacidades e as notas de sintaxe (edita-se);
  - `sondagens.toml` — os roteiros das sondagens (edita-se) e, num bloco delimitado no fim, os
    resultados registrados (grava só o comando);
  - `estrategia.toml` — o que se decide fazer na base: critérios, cobertura, redução,
    composição, consultas de campo, subconjuntos, radical, curadas, execução, sementes,
    ressalvas e a prosa de execução (edita-se);
  - `procedimento.md` — o procedimento de busca, saída de geração (não se edita).
  A pasta é fechada: arquivo fora desses quatro reprova a base.
- **BREAKING — configuração.** Saem `[documentos] procedimento`,
  `[documentos] procedimento_fonte` e `[dados] sondagens`; cada chave retirada reprova a
  configuração com CONFIGURACAO, nomeando a que a substitui.
- **Resultado da sondagem junto do roteiro.** `sondagens registrar` grava o resultado no
  bloco de resultados do `sondagens.toml` da base, com um selo (SHA-256 do conteúdo
  canônico do resultado); `dados conferir` reprova o resultado cujo selo não confere, isto
  é, editado à mão. O `id` e a forma da citação `BDn/<id>` não mudam.
- **Estado calculado, não transcrito.** A situação de todo elemento e regra que aponta uma
  sondagem é calculada do resultado registrado (sem resultado: `nao_verificado`; com
  resultado: o estado da leitura observada), e a citação também. O estado de cada
  capacidade é calculado do elemento que a sustenta: `medido`, `documentado` (fonte oficial
  ou secundária), `nao_verificado` ou `inexistente`. O adaptador aplica só capacidade
  `medido` ou `documentado`, e a estratégia que usa capacidade não aplicável reprova a base.
  Saem os campos editados `situacao`/`citacao` do elemento medido e `estado` da capacidade.
- **Procedimento em sete seções**, na ordem: (1) estado de verificação da sintaxe e
  capacidades; (2) critérios de elegibilidade e sua implementação; (3) strings por faceta e
  declaração de cobertura; (4) expressões e consultas operacionais; (5) conjunto-semente e
  procedimento de aderência; (6) instruções de execução, exportação, registro, variantes e
  ressalvas; (7) sondagens pendentes e registradas. "Como executar" e "Variantes" saem da §4
  para a §6; o roteiro e a tabela das sondagens saem da §1 para a §7.
- **`procedimentos iniciar <sigla>`** cria a pasta com os três arquivos editáveis, o
  derivável preenchido e o resto `PENDENTE`.
- **Migração** das quatro bases (wos, scopus, eric, brapci): cada fonte se divide nos três
  arquivos, os resultados de `data/sondagens.json` vão aos `sondagens.toml` com selo, os
  procedimentos se regeneram em `buscas/<sigla>/procedimento.md`, e os arquivos antigos e o
  exemplo em `buscas/` saem. A migração é única: não fica comando permanente.

O que a change **não** faz:

- não altera o motor (engine de derivação, flexão, composição, partição, derivação local,
  aderência, sensibilidade): as consultas da WoS e da Scopus saem iguais às de hoje;
- não renomeia comandos nem reagrupa skills (`superficie-da-busca`), não cria o relatório
  de indicadores nem leva limiares ao protocolo (`relatorio-de-indicadores`);
- não cria aprovação do pesquisador nem estado "pronto para execução": a §7 mostra as
  sondagens pendentes; um portão de aprovação é decisão de método, ainda não tomada;
- não troca `[[sintaxe]]` por chaves fixas de capacidade: a `categoria` mínima já dá a
  comparação entre bases;
- não altera o registro das execuções, o Zotero nem o arquivo de sementes.

## Capabilities

### New Capabilities

- `pasta-de-busca-por-base`: a pasta de cada base, a chave que a localiza, os quatro
  arquivos de nome fixo, a natureza de cada um, a pasta fechada e o início de uma base nova.
- `estado-calculado-da-sintaxe`: a situação dos elementos e regras e o estado das
  capacidades calculados dos resultados registrados, a regra de aplicação da capacidade e o
  bloqueio da estratégia que usa capacidade não aplicável.

### Modified Capabilities

- `fonte-do-procedimento`: a fonte deixa de ser um arquivo e passa aos três arquivos
  editáveis da pasta; saem a citação editada da medição, a situação editada do elemento
  medido e o estado editado da capacidade; o início cria a pasta.
- `sondagens-por-base`: o resultado passa ao bloco de resultados do `sondagens.toml`, com
  selo; sai a conferência do resultado "não incorporado"; roteiro e tabela vão à §7.
- `geracao-dos-procedimentos`: o procedimento vai a `buscas/<sigla>/procedimento.md`, com o
  esqueleto de sete seções.
- `cobertura-por-base`: as conferências leem os três arquivos; a citação de sondagem resolve
  no `sondagens.toml` da base; o campo `citacao` sai do elemento.
- `leitura-do-protocolo`: a base é localizada pela pasta de `[documentos] buscas`.
- `gramatica-do-protocolo`: o contrato traz um grupo por arquivo da pasta e o bloco de
  resultados das sondagens.
- `interface-de-comando`: chaves retiradas `[documentos] procedimento`,
  `[documentos] procedimento_fonte` e `[dados] sondagens`.
- `registro-das-execucoes`: o lugar dos resultados de sondagem citado no esquema fechado.
- `panorama-do-projeto`: o template expandido passa a ser o da pasta por base.

## Impact

- Código: `src/rsl/fonte.py`, `procedimentos.py`, `sondagens.py`, `gramatica.py`,
  `cobertura.py`, `dados.py`, `config.py`, `leitura.py`, `avaliacao/` (panorama e grafo) e o
  autoteste correspondente.
- Arquivos: `docs/procedimentos/*.toml` e `docs/procedimentos_busca_*.md` saem;
  `data/sondagens.json` sai; `buscas/` passa a ter uma pasta por base; `config.toml`,
  `docs/avaliacao.toml` (componentes e arestas), `README.md`, `docs/procedimentos.md`, o
  catálogo gerado e as skills que citam os caminhos.
- Efeito na busca: a BRAPCI (e a ERIC, se a estratégia dela usar a capacidade `numero`)
  passa a reprovar na geração até as sondagens que sustentam as capacidades terem
  resultado; o procedimento vigente da BRAPCI deixa de ser regenerável até lá.
- Pendências: `data/pendencias.json` ganha a pendência das capacidades sem lastro; PD10
  (sintaxe da BRAPCI) passa a citar a pasta nova.
