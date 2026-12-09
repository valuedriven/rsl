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
- [ ] 2.3 Gravadores sobre o TOML: `strings gerar --gravar` edita o campo `string` de
      `[protocolo] expressoes`, e `termos validar|padronizar --gravar` edita as listas de
      `[protocolo] controle_terminologico`, trocando só o valor afetado, com releitura antes de
      gravar e recusa se o arquivo mudou; casos do autoteste com a conferência desligada
- [ ] 2.4 Autoteste portado: os casos que mutam o Markdown (`ctx.texto`, `com_texto`,
      `d["locais"]`) em `validacao`, `versao`, `protocolo`, `geracao`, `avaliacao`,
      `gramatica`, `busca`, `atualizacao`, `configuracao` e `indicadores` passam a mutar o dado
      TOML; nenhum caso retirado sem o equivalente

## 3. Protocolo legível

- [ ] 3.1 `protocolo gerar [--gravar]`: monta o Markdown pela ordem da gramática; ensaio e
      gravação atômica; `documentos validar` reprova o gerado defasado; casos de
      `protocolo-legivel` no autoteste, com a conferência desligada falhando

## 4. Registro de coleta em TOML

- [ ] 4.1 Leitor e escritor TOML do registro (string literal multilinha para `texto`, troca
      só da entrada afetada); `execucoes importar` e os leitores de análise sobre o TOML;
      casos de aspas e de `'''` no autoteste
- [ ] 4.2 `scripts/migra_registro.py` (na change): converte o JSON e confere a igualdade das
      estruturas lidas

## 5. Caminho literal

- [ ] 5.1 `problemas_caminho_literal`: caminho relativo com primeiro segmento em pasta de seção
      vigente ou retirada, com marcador; exceções de URL e de caminho fora das seções; casos do
      marcador, da pasta retirada e do que não reprova, cada um falhando com a conferência
      desligada

## 6. Movimentação no projeto

- [ ] 6.1 `git mv` de `[protocolo] termos` para `protocolo/termos.toml`; gravação dos oito TOMLs
      após nova prova de equivalência sobre a versão corrente do protocolo de busca; retirada
      do `busca.md` como fonte configurada no mesmo commit (o leitor Markdown permanece);
      `config.toml` com as chaves novas
- [ ] 6.2 Conversão do registro para `registro_coleta.toml`; `dados validar` sem reprovação
- [ ] 6.3 `protocolo gerar --gravar`; `base gerar --gravar` e `catalogo gerar` se a saída mudar

## 7. Referências e specs

- [ ] 7.1 Skills, README, `OPENCODE.md`, guia e glossário: chaves novas no lugar do protocolo
      de busca e dos caminhos com marcador ou de pasta retirada; `documentos validar` sem
      reprovação
- [ ] 7.2 Deltas MODIFIED gerados por script para os requisitos que descrevem forma Markdown do
      protocolo ou o JSON do registro nas specs listadas no design (decisão 8); `openspec
      validate decomposicao-do-protocolo` e leitura do diff

## 8. Conferência final

- [ ] 8.1 `autoteste executar`, `dados validar` e `documentos validar` sem reprovação;
      `configuracao mostrar` com os mesmos valores de antes da decomposição
