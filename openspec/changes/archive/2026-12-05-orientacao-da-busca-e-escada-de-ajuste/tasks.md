# Tasks

## 1. Protocolo e decisão (pesquisador decide; agente redige a pedido)

- [x] 1.1 Redigir em `docs/protocolo_busca.md` a subseção `#### Objetivos da pesquisa e nível de revocação`, em "Fontes de informação" e antes de "Bases de dados": a tabela das dimensões A–E (situação do projeto, orientação, onde se materializa), a frase "Orientação geral: …." e a regra de decisão de D6, sem número. O pesquisador revisa a redação. Verificação: a subseção existe na posição exigida e foi revista pelo pesquisador.
- [x] 1.2 Acrescentar a tabela "Escada de ajuste" com os degraus de D2, já aceitos. Verificação: a escada está no protocolo como em D2.
- [x] 1.3 Acrescentar `capacidade_triagem` à tabela "Parâmetros de qualidade da busca", com o valor 2000 (design D7) e o uso. Verificação: a linha está na tabela, com o valor 2000.
- [x] 1.4 Registrar a emenda no histórico pela skill `registrar-decisao`: orientação, escada, regra, capacidade e admissão do `NOT`, sem contagem, citando os componentes de `projeto impacto`. Verificação: a entrada está em `data/historico.md`.

## 2. Gramática e leitura do protocolo

- [x] 2.1 Em `src/rsl/gramatica.py`, declarar a subseção, as duas tabelas, os domínios, a frase da orientação geral e o trecho da regra (sem valor), e acrescentar `capacidade_triagem` à tabela de parâmetros (inteiro positivo). No `config.toml`, acrescentar `padroes.capacidade_triagem = 2000`, com comentário no estilo das demais chaves; em `src/rsl/config.py`, incluí-la no esquema e validá-la como inteiro positivo. Verificação: `python3 -m rsl documentos gramatica` exibe tudo, como nos cenários de `gramatica-do-protocolo`; os cenários de configuração de `leitura-do-protocolo` estão no autoteste e reprovam o padrão inválido.
- [x] 2.2 No leitor do protocolo, validar as dimensões, a escada e a regra e expor a escada lida; em `configuracao mostrar`, mostrar a capacidade com a origem. Verificação: os cenários de `leitura-do-protocolo` estão no autoteste e passam, e cada caso de reprovação novo foi demonstrado reprovando.

## 3. Fonte e geração do procedimento

- [x] 3.1 Retirar `[prosa] variantes`, com a mensagem que aponta `[[variantes]]`. Proibir título de qualquer nível em `[prosa]` e na `forma`. Validar `[[variantes]]`: classe, degrau, disparo, categoria de sintaxe da base e capacidade declarada. Atualizar o modelo de `busca iniciar`. Verificação: cenários de `fonte-do-procedimento` no autoteste, cada reprovação demonstrada.
- [x] 3.2 Gerar a "Variantes previstas" da §6: orientação geral, grupos por classe, ordem da escada, título com degrau e ajuste, disparo com parâmetro e comando sem valor, texto fixo por classe (com a inspeção do `NOT`). Verificação: cenários de `geracao-dos-procedimentos` no autoteste.

## 4. Migração das quatro bases (mesmo bloco do item 3, porque a fonte antiga deixa de ler)

- [x] 4.1 Converter as variantes de `buscas/{wos,scopus,eric,brapci}/estrategia.toml` para `[[variantes]]` conforme a tabela de D8, sem mudar a forma de nenhuma consulta: desmembrar a negação do ERIC em R3 e P4 e fazer a instrução 5 do `como_executar` do ERIC remeter à escada de revocação. Verificação: `python3 -m rsl busca gerar <sigla>` (ensaio) sem reprovação nas quatro bases; o diff da §6 só reordena, renomeia e acrescenta o texto fixo.
- [x] 4.2 Se algum degrau usado não tiver elemento de sintaxe que o sustente na base (por exemplo, `filtros` para a categoria na WoS e na Scopus), acrescentar o elemento com fonte ou sondagem, ou registrar a pendência. Não se rebaixa a verificação. Verificação: a leitura das quatro bases aprova, ou a pendência está em `data/pendencias.json`.
- [x] 4.3 Regenerar `python3 -m rsl busca gerar --gravar` nas quatro bases e `catalogo gerar --gravar`, se o catálogo mudar. Verificação: `python3 -m rsl documentos conferir` sem reprovação.

## 5. Indicador de volume

- [x] 5.1 Calcular `volume_triagem` na seção da união de `busca indicadores`, com a leitura da regra de D6, a origem da capacidade e o `defasado`. Verificação: cenários de `relatorio-de-indicadores` no autoteste.
- [x] 5.2 Acrescentar `volume_triagem` a `docs/glossario.toml`: pergunta, conjunto, numerador, denominador, parâmetro e consequência, sem valor. Verificação: a entrada está no glossário.

## 6. Documentação e conferência final

- [x] 6.1 Atualizar o mapa do README (`estrategia.toml` com as variantes), `docs/procedimentos.md` e as skills `adaptar-base` e `elaborar-expressoes-de-busca` onde citam `[prosa] variantes` ou "Camada de precisão". Verificação: `grep -rn "prosa\] variantes"` fora de `openspec/` não retorna nada.
- [x] 6.2 Rodar `python3 -m rsl projeto autoteste` e `documentos conferir`. Verificação: os dois sem reprovação, com o resultado relatado na change.

Resultado da 6.2 (2026-12-05): `projeto autoteste` sem falha, com saída PARCIAL só pelos casos
que os dados correntes não permitem executar (proposta de padronização, execução defasada,
retorno zero), alheios a esta change; `documentos conferir` sem reprovação.

Conferência da migração (4.1, D8), 2026-12-05: as consultas literais estão preservadas, e o
pesquisador aceitou a reclassificação e os ajustes de redação das variantes.
