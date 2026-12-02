# Tasks

## 1. Leitura calculada

- [ ] 1.1 Gramática do `sondagens.toml`: campos `relacao` e `conferir` em
  `[[sondagens.leituras]]`, com as reprovações de "Leitura declarada como relação entre
  retornos"; `documentos gramatica` passa a descrevê-los.
- [ ] 1.2 `busca sondar`: cálculo da leitura, `--conferido`, recusas de ambiguidade e de
  divergência, campo `leitura_origem` no resultado e no selo; `dados conferir` aceita o campo
  novo e reprova valor fora do domínio.
- [ ] 1.3 Autoteste do bloco: cada recusa e cada reprovação com o caso que falha quando a regra
  está desligada; rodar `projeto autoteste`.

## 2. Registro em lote das sondagens

- [ ] 2.1 Chave `[saidas] folha_sondagens` no `config.toml` e na conferência da configuração.
- [ ] 2.2 `busca sondar <sigla> --folha [SDn ...]`, com `--substituir`, na ordem da §7.
- [ ] 2.3 `busca sondar <sigla> --lote`: validação de todas as sondagens preenchidas, recusa
  conjunta e uma só gravação atômica do bloco.
- [ ] 2.4 Autoteste do bloco, inclusive tudo ou nada e folha protegida; rodar
  `projeto autoteste`.

## 3. Importação por manifesto

- [ ] 3.1 `busca importar --lote`: leitura do manifesto, conferência prévia sem Zotero e
  recusa conjunta.
- [ ] 3.2 Importação sequencial, pulo pelo identificador já registrado e parada sem nova
  tentativa em FONTE_EXTERNA, listando as entradas restantes.
- [ ] 3.3 Autoteste do bloco com Zotero simulado, inclusive a retomada; rodar
  `projeto autoteste`.

## 4. Cascata e atualização

- [ ] 4.1 Verificações devolvem os componentes que nomeiam; `projeto cascata` atribui a
  reprovação só à aresta correspondente e relata `ok na aresta` e `reprovado, não localizado`.
- [ ] 4.2 Gramática de `docs/avaliacao.toml`: campo `comando` e o conjunto fechado do
  `design.md`; reprovação do comando fora dele.
- [ ] 4.3 `projeto atualizar` com e sem `--gravar`, parada na primeira falha e lista final
  das ações `remedir` e `revisar`; entrada em `interface-de-comando`.
- [ ] 4.4 Autoteste do bloco, com a atribuição provada no caso da pasta ilegível de uma base;
  rodar `projeto autoteste`.

## 5. Panorama

- [ ] 5.1 `projeto panorama --resumo` e `--falhas`, somente leitura, sem omitir pendência,
  conferência reprovada nem métrica defasada.
- [ ] 5.2 Autoteste das duas views; rodar `projeto autoteste`.

## 6. Documentação e skills

- [ ] 6.1 `docs/procedimentos.md`: passos de sondagem e de execução pelo lote, `projeto
  atualizar` nas ordens de regeneração; `catalogo gerar --gravar`.
- [ ] 6.2 Skills `sondar-base` (folha, `relacao`, `conferir`), `executar-busca` (manifesto) e
  `revisar-projeto` (`--falhas`, `projeto atualizar`); `README.md` só onde cita caminho ou
  chave nova.
- [ ] 6.3 Propor ao pesquisador, sem aplicar, a forma `relacao` das leituras dos roteiros da
  BRAPCI e da ERIC sem resultado, para ele conferir e gravar na fonte.
