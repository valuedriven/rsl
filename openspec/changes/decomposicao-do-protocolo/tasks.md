# Tarefas

## 1. Configuração e gramática

- [x] 1.1 `config.py`: chaves `[protocolo] questoes`, `controle_terminologico`, `expressoes`,
      `criterios`, `revocacao`, `fontes`, `procedimentos`, `instrumentos`; seção `[relato]` com
      `pasta` e `protocolo`; `[protocolo] busca` reprova nomeando as oito chaves; registro
      `.json` reprova; conferido por casos novos do autoteste
- [x] 1.2 `gramatica.py`: esquema TOML de cada arquivo (tabelas, campos, tipo, exigência,
      domínio, prosa), nome de exibição de cada tabela e ordem do protocolo legível;
      `gramatica mostrar` com um grupo por chave; autoteste por elemento exigido

## 2. Leitores TOML e prova de equivalência

- [x] 2.1 Leitores dos oito arquivos entregando a mesma estrutura que o leitor Markdown entrega
      hoje (facetas, quadro, expressões, papéis, parâmetros, critérios, escada, bases,
      instrumentos); reprovações de `arquivos-do-protocolo` com o caso que falha quando a
      conferência é desligada
- [x] 2.2 `scripts/migra_protocolo.py` (na change): converte o protocolo de busca corrente nos
      oito TOMLs e compara campo a campo a estrutura lida pelos dois leitores; diferença
      impede a retirada. Executar em ensaio sobre o protocolo real e relatar o resultado
- [x] 2.3 Gravadores sobre o TOML: `strings gerar --gravar` edita o campo `string` de
      `[protocolo] expressoes`, e `termos validar|padronizar --gravar` edita as listas de
      `[protocolo] controle_terminologico`, trocando só o valor afetado, com releitura antes de
      gravar e recusa se o arquivo mudou; casos do autoteste com a conferência desligada
- [x] 2.4 Autoteste portado: os casos que mutam o Markdown (`ctx.texto`, `com_texto`,
      `d["locais"]`) em `validacao`, `versao`, `protocolo`, `geracao`, `avaliacao`,
      `gramatica`, `busca`, `atualizacao`, `configuracao` e `indicadores` passam a mutar o dado
      TOML; nenhum caso retirado sem o equivalente

## 3. Protocolo legível

- [x] 3.1 `protocolo gerar [--gravar]`: monta o Markdown pela ordem da gramática; ensaio e
      gravação atômica; `documentos validar` reprova o gerado defasado; casos de
      `protocolo-legivel` no autoteste, com a conferência desligada falhando

## 4. Movimentação no projeto

- [x] 4.1 `git mv` de `[protocolo] termos` para `protocolo/termos.toml`; gravação dos oito TOMLs
      após nova prova de equivalência sobre a versão corrente do protocolo de busca; retirada
      do `busca.md` como fonte configurada no mesmo commit (o leitor Markdown permanece);
      `config.toml` com as chaves novas
- [x] 4.2 `protocolo gerar --gravar`; `base gerar --gravar` e `catalogo gerar` se a saída mudar

## 5. Referências e specs

- [ ] 5.1 Skills, README, `OPENCODE.md`, guia e glossário: chaves novas no lugar do protocolo
      de busca; `documentos validar` sem reprovação
- [ ] 5.2 Deltas MODIFIED gerados por script para os requisitos que descrevem forma Markdown do
      protocolo nas specs listadas no design (decisão 8); `openspec
      validate decomposicao-do-protocolo` e leitura do diff

## 6. Conferência final

- [ ] 6.1 `autoteste executar`, `dados validar` e `documentos validar` sem reprovação;
      `configuracao mostrar` com os mesmos valores de antes da decomposição
