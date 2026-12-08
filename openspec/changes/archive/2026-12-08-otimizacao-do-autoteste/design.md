# Design

## Context

Ver `proposal.md` — Why. A bateria é de mutação: `Grupo.espera` roda a conferência sobre
uma cópia com um defeito e exige o código; `Grupo.testa` afirma um comportamento. Medição
no estado atual: 2.068 casos em cerca de 11 min 20 s; dez grupos concentram 84% do tempo.

O custo é a **recomputação do projeto inteiro por asserção**: `S.coletar` custa ~16 s e é
chamado 5 vezes no mesmo grupo; `I.calcula` ~14 s e é chamado 4 vezes; `conferir` ~1,2 s e é
chamado mais de 200 vezes; uma avaliação completa custa ~14 s e o grupo de `--json` a chama
7 vezes. As primitivas puras (`termos_atingidos`, cobertura e derivação de base) repetem
trabalho dentro de cada chamada e entre chamadas.

Restrições que moldam o desenho:

- não há estado de módulo no projeto (`contexto.py`); o contexto é passado explicitamente;
- o autoteste troca `Path.read_text`, `builtins.open`, `os.*`, `I.defasadas` e
  `R.componentes_nomeados` para provar as guardas — um cache de topo mascararia essas provas;
- a garantia é por construção: cache sem prova de invalidação é uma conferência que pode
  aprovar em silêncio (`AGENTS.md` §8);
- `refatoracao-terminologica` renomeia `busca`→`base`, `triagem`→`filtragem` e
  `sonda`→controle nos mesmos arquivos de autoteste e interface.

## Goals / Non-Goals

**Goals:**

- reduzir o tempo para a meta de ~5 min, sem remover caso e sem mudar o que cada caso prova;
- manter o portão de coerência inicial intacto;
- saída padrão legível (só falhas e resumo), com detalhe sob demanda;
- permitir rodar uma área em desenvolvimento e ver o custo de cada grupo.

**Non-Goals:**

- paralelizar grupos;
- apagar, fundir ou afrouxar casos;
- mudar limiar, regra de conferência ou dados da prova principal;
- trocar a fonte do procedimento ou o protocolo.

## Decisions

### 1. Cachear primitivas puras por conteúdo, com o memo explícito

Cachear **funções puras de dados explícitos** — casamento de termos da base, cobertura e
derivação de base, leitura de exportação no mesmo cálculo, calibração — e não os comandos de
topo (`conferir`, `coletar`, `calcula`).

- **Por quê:** um cache de topo devolveria resultado velho quando o teste troca `read_text`
  ou desliga uma marca; um cache de primitiva pura só depende do conteúdo de entrada.
- **Chave:** digest do conteúdo de cada entrada da primitiva; leitura de arquivo entra com
  caminho, tamanho e mtime (ou conteúdo). Chave derivada do conteúdo, nunca de um contador
  mantido à mão.
- **Onde vive:** no contexto de execução ou no objeto de cálculo, passado explicitamente e
  descartado ao fim do comando. Não há `lru_cache` de módulo.
- **Prova:** uma caso por primitiva cacheada muda uma entrada da chave e exige resultado
  novo. Sem isso, o cache não entra.
- **Alternativas descartadas:** cache de topo (mascara guarda provada por monkeypatch);
  `lru_cache` global (viola “sem estado de módulo” e não tem invalidação); memo só no
  autoteste (não resolve a recomputação dentro de `coletar` nem beneficia `projeto avaliar`).

Granularidade: o cache de cada medida usa só as entradas que ela lê, para que uma variante
que muda `dados.registro` recompute a medida afetada e reusa as demais.

### 2. Um estado calculado por grupo, uma invocação real por caminho de comando

Nos grupos caros, o caso deriva do estado já calculado em vez de repetir a computação:

| Grupo | Hoje | Depois |
| --- | --- | --- |
| `panorama: resumo e falhas` | 5 × `coletar` | 1 × `coletar`; as opções renderizam o mesmo estado |
| `panorama e degradação` | 5 × `coletar` | 1 × estado base; as degradações reais só recalculam o que muda |
| `contrato de --json` | 7 × avaliação | 1 × avaliação; variantes de renderização e de `--secao` reusam |
| `indicadores da busca` | 4 × `calcula` | 1–2 × `calcula` real; as provas de marca desligada usam corpus sintético mínimo |

Regra: **cada caminho de comando é invocado de verdade ao menos uma vez**; o reuso vale para
as asserções sobre o mesmo resultado. Quando o caso existe para provar que o comando coleta,
ele continua chamando o comando; quando existe para provar a renderização ou o código, parte
do estado capturado.

- **Por quê:** é a maior parcela do tempo e não altera a prova.
- **Alternativa descartada:** trocar todos os dados reais por sintéticos (reduziria a
  cobertura do caso real, que é a prova de integração).

### 3. Saída silenciosa, `--grupo` e `--tempo`

- `Grupo.ok` deixa de imprimir; o grupo guarda os aprovados e o relator os mostra só com
  `--detalhado`. Falhas, casos não executados e resumo por grupo continuam sempre.
- Cada grupo recebe uma **chave de área** estável (`protocolo`, `configuracao`, `sementes`,
  `zotero`, `validacao`, `versao`, `dados`, `geracao`, `derivado`, `procedimentos`, `lote`,
  `busca`, `indicadores`, `gramatica`, `avaliacao`, `atualizacao`, `catalogo`,
  `nomes-antigos`, `interface`, `contagem`). Vários grupos podem compartilhar a chave.
  `--grupo CHAVE` roda só os grupos dessa chave, depois do portão, e termina PARCIAL quando
  não há falha. Chave inexistente termina USO.
- `--tempo` usa `time.perf_counter` em volta de cada grupo e imprime o total; não muda o
  resultado nem a contagem.
- **Alternativas descartadas:** selecionar pelo nome impresso (longo e renomeado pela
  `refatoracao-terminologica`); por índice (instável); um processo por grupo (custo e troca
  de globais).

### 4. Ordem em relação a `refatoracao-terminologica`

Executar esta change **antes** da refatoração: ela reduz o custo do laço de verificação que
a refatoração vai repetir, e as renomeações são mecânicas sobre os testes já otimizados. As
chaves de `--grupo` são de área, não de nome de comando, e sobrevivem à renomeação. Se a
refatoração começar primeiro, esta change é rebaseada sobre ela.

## Risks / Trade-offs

- **Cache mascara defeito por chave incompleta** → chave derivada de todo insumo da
  primitiva; caso de invalidação por primitiva; sem cache de topo.
- **Teste que troca I/O recebe resultado cacheado** → funções que leem o mundo ficam fora do
  cache ou recebem a chave com o conteúdo lido; o caso do `read_text` que reprova continua
  sobre caminho não cacheado.
- **Reuso apaga a prova de que o comando calcula** → ao menos uma invocação real por caminho,
  com a asserção de que o comando foi chamado.
- **`--grupo` dá falsa confiança** → PARCIAL explícito e mensagem de escopo reduzido no
  resumo e na ajuda.
- **Saída silenciosa quebra quem lê `[ok]`** → nenhum consumidor identificado; o resumo
  mantém a contagem por grupo e `--detalhado` restaura a lista.
- **Estimativa de tempo incerta** → a tarefa mede antes e depois e registra o número; a meta
  de ~5 min orienta, não é portão de aceite.
- **Memória do cache com 7 mil registros** → vida limitada ao comando e descarte no fim;
  limite de tamanho fica como questão aberta.

## Migration Plan

Sem migração de dados ou configuração. As opções novas são aditivas; a mudança de saída
padrão é documentada na ajuda e no README. Reverter é retirar as opções e os caches, sem
tocar nos casos. Medir o baseline depois de o portão corrente ficar limpo (hoje reprova em
ERIC/FCT2), para que o antes e o depois sejam comparáveis.

## Open Questions

- `--grupo` aceitar mais de uma chave na mesma chamada? Adiável; a forma atual é aditiva.
- Limitar o tamanho do cache? Adiável; a vida por comando já limita o pico atual e a medição
  decide se é necessário.
