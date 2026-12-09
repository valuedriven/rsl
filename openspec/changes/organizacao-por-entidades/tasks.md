# Tarefas

## 1. Preparação

- [x] 1.1 Retirar `openspec/changes/gestao-unificada-dos-termos/` (absorvida; o git a guarda)

## 2. Configuração por entidade

- [x] 2.1 `config.py`: seções `[protocolo]`, `[gestao]`, `[gestao.plano]`, `[execucao]` e
      `[temporarios]` com as chaves do mapeamento; `pasta` obrigatória nas três versionadas;
      chave fora da pasta, pasta nos temporários, ignorada pelo `.gitignore` ou sobreposta
      reprova com CONFIGURACAO
- [x] 2.2 Seções `[documentos]`, `[documentos.protocolo]`, `[dados]`, `[analise]` e
      `[dados] reservados` reprovam nomeando a chave nova; mensagens das chaves já retiradas
      (`ficha`, `procedimento_fonte`, `[saidas] sensibilidade`, protocolo na raiz etc.)
      atualizadas para as chaves novas; `protocolo` na raiz distingue valor de caminho da
      seção `[protocolo]`
- [x] 2.3 `dados validar`: pastas das entidades fechadas, com `{sigla}` e `{base}` expandidos;
      `documentos validar`: chave ausente para `[protocolo]`, `[gestao]` e `[gestao.plano]`
- [x] 2.4 `documentos validar`: caminho literal em arquivo versionado, com o conjunto derivado
      da configuração e as exceções do design; mensagem com arquivo, linha e chave

## 3. Código sem caminho fixo

- [x] 3.1 `achados.py`, `avaliacao/comandos.py`, `avaliacao/estado.py` e mensagens de
      `config.py`: caminho só pela configuração (pendências por `[gestao] pendencias`, pasta da
      base por `[execucao] buscas`)
- [x] 3.2 Plano por `[gestao.plano]` na etapa M1, no relatório e no panorama
- [x] 3.3 Componente de artefato do grafo por `chave`; `caminho` reprova com
      PROTOCOLO_ILEGIVEL; esquema na gramática
- [x] 3.4 Gerador do procedimento e do catálogo citam a chave, não o caminho

## 4. Gestão dos termos (absorvida)

- [x] 4.1 Gramática: esquemas de `[[termos]]` e `[[palavras]]` do arquivo de termos, do
      registro de consultas (só campos do script) e de `[[formas_da_base]]`; retirar o do
      arquivo de exceções; `gramatica mostrar` com os grupos novos
- [x] 4.2 Leitores do arquivo de termos e do registro de consultas; visão combinada por chave
      para os chamadores de `termos/registro.py`; conferência de `equivale`
- [x] 4.3 `termos validar --gravar`: sincroniza os dois arquivos com o quadro, tudo ou nada,
      preservando o resto byte a byte; `documentos validar` reprova a dessincronia
- [x] 4.4 `flexao.py`: precedência termo → palavra → regra, palavra principal por idioma,
      origem no ensaio; relatos de contagem redundante e palavra candidata
- [x] 4.5 `[[formas_da_base]]` no leitor do adaptador; termo de lista fora do quadro e das
      formas reprova; `base gerar`: sincronia das listas da `estrategia.toml` e recusa da
      seleção defasada, com escrita só dos trechos afetados
- [x] 4.6 `termos migrar --de-validacao --de-flexoes [--gravar]` com a configuração nova:
      divisão dos campos, exceções para `[[termos]]`, exceção fora do quadro listada, formas
      fora do quadro para `[[formas_da_base]]`, recusa com destino existente, palavras
      candidatas ao fim

## 5. Autoteste

- [x] 5.1 Casos dos requisitos de `organizacao-por-entidades`, dos MODIFIED de
      `interface-de-comando` e `cascata-dos-artefatos` e dos absorvidos, cada conferência nova
      com o caso que falha quando ela é desligada; fixtures sem caminho igual ao do projeto
- [x] 5.2 Migração conferida campo a campo sobre uma cópia dos arquivos reais

## 6. Movimentação no projeto

- [x] 6.1 `git mv` de cada arquivo conforme o mapeamento; `config.toml` reescrito por
      entidade, com os comentários atualizados
- [x] 6.2 Plano dividido em um arquivo por seção, títulos e numeração inalterados
- [x] 6.3 `avaliacao.toml`: componentes de artefato por `chave`
- [ ] 6.4 Regenerar procedimentos (`base gerar --gravar`) e catálogo (`catalogo gerar`)

## 7. Referências por chave

- [x] 7.1 Skills, README (mapa e "Quem escreve", com chaves e as regras herdadas do arquivo de
      termos), `OPENCODE.md`, protocolo, guia e plano: caminho trocado pela chave; entradas
      antigas do registro de decisões mantidas
- [x] 7.2 Skills `estabelecer-controle-terminologico`, `adaptar-base` e
      `elaborar-expressoes-de-busca`: onde declarar contagem, palavra, equivalência e forma da
      base

## 8. Specs

- [ ] 8.1 Script que gera, a partir do mapeamento, os blocos MODIFIED dos requisitos das specs
      principais que citam caminho literal ou chave antiga, acrescentados aos deltas desta
      change; `openspec validate` e leitura do diff

## 9. Execução e conferência

- [ ] 9.1 `autoteste executar`, `dados validar`, `documentos validar` sem reprovação
- [ ] 9.2 Ensaio de `termos migrar` no projeto real, conferido; o pesquisador roda os passos 4
      e 5 do plano de migração
