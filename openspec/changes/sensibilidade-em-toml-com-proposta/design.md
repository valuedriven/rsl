# Design

## Context

`conferencia sensibilidade` calcula a perda (registros da sonda que a executada não traz,
chaveados por DOI ou título), ordena por título, sorteia sistematicamente um a cada
`max(1, perdidos // amostra_sensibilidade)` e grava a perda inteira num CSV com a marca de
amostra e a coluna `elegivel`, preservando a classificação anterior por chave.
`conferencia simular` recalcula a perda das exportações e só usa a amostra classificada. Os
registros lidos trazem título, resumo, palavras-chave, ano e DOI.

## Goals / Non-Goals

**Goals:** arquivo de classificação curto e editável à mão; leitura mais rápida da amostra;
nenhuma classificação perdida; seleção da amostra intocada.

**Non-Goals:** classificar automaticamente; marcar "provável"; mudar o estimador da fração.

## Decisions

- **TOML só com a amostra.** A perda completa é derivável das exportações e vai a
  `tmp/perda_<base>.csv`. Ordem dos campos em cada `[[amostra]]`: `chave`, `elegivel`,
  `nota`, `titulo`, `ano`, `doi` — o que se preenche vem primeiro. `elegivel` aceita `""`,
  `"sim"` e `"não"`; outro valor reprova com DADOS, nomeando a chave. Gravação atômica, com
  cabeçalho fixo que diz o que se edita.
- **Ordem de leitura por semelhança.** Vetor TF-IDF (título, resumo, palavras-chave,
  normalizados, sem palavras vazias) de cada registro da amostra contra o de cada semente
  ativa da cópia do Zotero; a nota do registro é a maior semelhança (cosseno). Calculado com
  a biblioteca padrão, sem dependência nova. A nota não se grava no TOML: só a ordem. A
  visão de leitura mostra a nota, para quem quiser conferir.
  - Alternativas descartadas: critérios mecânicos (1 de 23 não elegíveis sinalizados na
    Scopus); marca "provável" com ponto de corte (ancora o juízo; corte arbitrário com 53
    casos); embeddings (dependência nova e opaca).
  - Sementes de todas as bases, não só as da base: a semelhança é temática, não de indexação.
- **Seleção independe da ordem.** A amostra é escolhida antes e pelo mesmo procedimento de
  hoje; a ordem só reordena o que já foi escolhido. O autoteste prova que trocar as sementes
  não muda o conjunto da amostra.
- **Sem cópia das sementes, ordem por título.** O comando grava a amostra na ordem do título e
  relata que a ordem por semelhança não foi aplicada, nomeando `sementes copiar`. A medida da
  sensibilidade não depende das sementes e não deve ser bloqueada por elas.
- **`[[fora_da_amostra]]`.** Quando a perda muda de tamanho, o passo da seleção muda e uma
  chave classificada pode sair da amostra sem sair da perda. A classificação vai a
  `[[fora_da_amostra]]`, relatada na saída, e não conta na fração. Se a chave voltar à
  amostra numa regravação, a classificação volta com ela. Alternativa descartada: manter a
  chave na amostra — tira o caráter sistemático da seleção e enviesa a fração.
- **Concordância.** Com a amostra inteira classificada: AUC da ordem contra `elegivel` e
  número de elegíveis por terço da ordem, com o tamanho da amostra e a declaração de que
  mede o sinal de leitura, sobre essa amostra, e que as sementes podem ter influenciado o
  juízo.

## Risks / Trade-offs

- [A ordem ancora o juízo do pesquisador] → só ordem, sem nota no arquivo que se edita;
  concordância relatada para que a ajuda seja medida, e não presumida.
- [AUC sobre 53 casos é instável] → relatado com o tamanho; não há limiar nem decisão
  tomada sobre ela.
- [Edição à mão quebra o TOML] → leitura recusa com DADOS, nomeando a linha; o arquivo
  anterior fica no git.
- [Regravação desfaz ordem que o pesquisador mudou à mão] → a ordem é saída; o cabeçalho diz
  que só `elegivel` e `nota` se preservam.

## Migration Plan

1. Implementar a gravação do TOML, a ordem, a visão de leitura e a perda completa, com
   autoteste; ler a classificação anterior do TOML.
2. Converter, por script de uso único, cada CSV: chave e `elegivel` das linhas da amostra; as
   linhas classificadas fora da amostra, se houver, vão a `[[fora_da_amostra]]`.
3. Rodar `conferencia sensibilidade` nas duas bases e conferir que as 53 classificações da
   Scopus continuam, chave a chave; `git rm` dos CSV.

Reversão: `git revert`; os CSV voltam do histórico.
