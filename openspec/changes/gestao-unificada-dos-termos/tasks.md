# Tarefas

## 1. Configuração e gramática

- [ ] 1.1 `config.py`: chaves `[dados] termos` e `[dados] consultas`; `[dados] validacao` e
      `[dados] flexoes` reprovam com CONFIGURACAO, nomeando as chaves novas e `termos migrar`,
      exceto em `termos migrar`
- [ ] 1.2 `gramatica.py`: esquemas de `[[termos]]` e `[[palavras]]` do arquivo de termos, do
      registro de consultas (só campos do script) e de `[[formas_da_base]]` no
      `adaptador.toml`; retirar o esquema do arquivo de exceções; `gramatica mostrar` com os
      grupos novos

## 2. Leitura e sincronização

- [ ] 2.1 Leitor do arquivo de termos (reprovações do esquema e de `contagem`/`formas`/`origem`)
      e do registro de consultas (decisão nele reprova)
- [ ] 2.2 Visão combinada por chave para os chamadores de `termos/registro.py`, sem mudar os
      campos que eles leem
- [ ] 2.3 `termos validar --gravar`: sincronizar os dois arquivos com o quadro (criar tabela
      vazia, retirar a do termo que saiu, preservar o resto byte a byte), com gravação tudo ou
      nada; `documentos validar` reprova a dessincronia do arquivo de termos
- [ ] 2.4 Conferência de `equivale`

## 3. Flexão

- [ ] 3.1 `flexao.py`: contagem pela precedência termo → palavra → regra; palavra principal
      por idioma; origem `termo`/`palavra`/`regra` no ensaio
- [ ] 3.2 Relatos de contagem redundante e de palavra candidata, em `documentos validar` e
      `termos validar`

## 4. Bases

- [ ] 4.1 `[[formas_da_base]]` no leitor do adaptador; forma escrita sem flexão; forma também
      no quadro reprova; termo de lista fora do quadro e das formas da base reprova
- [ ] 4.2 `busca gerar`: sincronia das listas da `estrategia.toml` (retirada de toda lista do
      termo fora da STR; retirada de `[[reducao]]` do termo fora do quadro; acréscimo só à forma
      radical), no ensaio e no `--gravar`, com escrita só dos trechos afetados
- [ ] 4.3 Seleção (subconjunto, forma curada) sem termo da STR reprova e recusa o `--gravar`,
      com as duas saídas

## 5. Migração

- [ ] 5.1 `termos migrar --de-validacao --de-flexoes [--gravar]`: divisão dos campos,
      exceções para `[[termos]]`, exceção fora do quadro listada, formas fora do quadro das
      listas para `[[formas_da_base]]` (motivo do rótulo ou PENDENTE), recusa com destino
      existente, sem apagar os anteriores, palavras candidatas ao fim

## 6. Autoteste

- [ ] 6.1 Casos dos requisitos de `gestao-dos-termos`, `flexao-dos-termos`,
      `validacao-terminologica`, `interface-de-comando`, `adaptador-de-base` e
      `gramatica-do-protocolo`, cada conferência nova com o caso que falha quando ela é
      desligada; migração conferida campo a campo sobre uma cópia dos arquivos reais

## 7. Documentação e execução no projeto

- [ ] 7.1 README: mapa e "Quem escreve" (arquivo de termos: pesquisador e `termos validar
      --gravar`; registro de consultas: script; `estrategia.toml`: também `busca gerar
      --gravar`; `[[formas_da_base]]`); `config.toml` comentado
- [ ] 7.2 Skills `estabelecer-controle-terminologico`, `adaptar-base` e
      `elaborar-expressoes-de-busca`: onde declarar contagem, palavra, equivalência e forma da
      base
- [ ] 7.3 `autoteste executar`; ensaio de `termos migrar` no projeto real, conferido antes
      que o pesquisador grave; o pesquisador roda os passos do plano de migração
