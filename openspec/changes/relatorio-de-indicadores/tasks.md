# Tasks

## 1. Pré-condições e limiares no protocolo

- [ ] 1.1 Conferir que `buscas-por-base` e `superficie-da-busca` estão arquivadas, revalidar
  com `openspec validate relatorio-de-indicadores --strict` e confirmar que o delta de "Ponto
  de entrada único" difere da spec principal só pela linha de `busca indicadores`. Obter do
  pesquisador o valor da fração cega máxima e a confirmação do numerador (design, Open
  Questions).
- [ ] 1.2 Declarar na gramática a tabela "Parâmetros de qualidade da busca", com as quatro
  chaves (D3), e os quatro trechos que remetem a ela. Fazer `leitura.py` lê-la com
  precedência sobre `[padroes]`, reprovando valor ilegível, faixa invertida, parâmetro
  desconhecido e percentual nos quatro trechos (D4). Validar o padrão mesmo com o parâmetro
  declarado. Verificar com os casos de `leitura-do-protocolo` e `gramatica-do-protocolo`, cada
  um falhando com a validação desligada, e com `configuracao mostrar` exibindo a origem
  `protocolo`.
- [ ] 1.3 Redigir e apresentar ao pesquisador o texto da emenda. Ele traz a tabela com os
  valores vigentes (80%, 5% a 15%, 10%) e o valor da fração cega que o pesquisador decidiu,
  com a coluna `Uso` de cada linha. Traz também as remissões da regra de ajuste, da nota da
  EB4 e da coluna "Uso dos resultados" da EB4 e da EB5, e a leitura da faixa pelo intervalo
  (D6). Com o aceite, aplicar ao `docs/protocolo_busca.md` e registrar
  a emenda em `data/historico.md`. Verificar com `documentos conferir` sem reprovação e com
  `configuracao mostrar` dando os mesmos valores de antes.
- [ ] 1.4 Atualizar o comentário de `[padroes]` no `config.toml` (o valor é padrão do
  protocolo) e acrescentar `fracao_cega`, com o aceite do pesquisador, porque o arquivo é
  dele; verificar com `configuracao mostrar`.

## 2. Cálculo único

- [ ] 2.1 Criar `src/rsl/busca/indicadores.py` (D1), chamando as funções existentes de
  aderência, derivação, fidelidade e sensibilidade. Incluir a calibração (D2), o intervalo e
  a leitura da faixa (D6), a fração cega (D7), a continência só entre expressões executadas,
  a união, `não medido`, `parcial` e `defasado`. Antes, conferir se as funções existentes
  devolvem numerador e denominador separados; verificar com os casos de autoteste de
  `relatorio-de-indicadores`, cada um falhando com o cálculo ou a marca desligada.
- [ ] 2.2 Ligar `avaliacao/registro.py` ao módulo único, acrescentando a verificação
  `calibracao` (D8).
  Comparar o dossiê de `projeto avaliar --json` antes e depois sobre os dados atuais e
  registrar as diferenças no relato; verificar com o caso "Mesmo valor nos dois relatórios".

- [ ] 2.3 Propor ao pesquisador o critério de calibração em `docs/avaliacao.toml` (seção
  "busca", tipo medida, verificação `calibracao`, peso a decidir) e, com o aceite, aplicá-lo.
  Verificar com o caso "Calibração no dossiê": o critério é exibido e o índice da seção não
  muda.

## 3. Comando e relatório

- [ ] 3.1 Acrescentar `[saidas] indicadores` à configuração e ao esquema, com recusa da chave
  ausente; verificar com os casos de `interface-de-comando`.
- [ ] 3.2 Criar `busca indicadores [<sigla>]`, com gravação atômica em `[saidas] indicadores`
  na forma de D5, sem rede nem Zotero; verificar com o autoteste que bloqueia `urllib` e com
  a execução sobre os dados atuais, que mostra aderência e sensibilidade `defasado` onde PD31
  se aplica.
- [ ] 3.3 Atualizar o guia (tabela "Índices da localização dos estudos" e o passo "Avaliar
  a pertinência e a relevância dos resultados", com `busca indicadores` como script
  principal). Na tabela, corrigir o denominador da aderência (sementes indexadas na base),
  acrescentar a calibração e trocar "Cobertura de campo" das exportações por "Fração cega",
  com `fracao_cega`. Atualizar também a skill `avaliar-busca` e o README; regenerar com `catalogo gerar --gravar` e
  verificar que ele não reprova.

## 4. Integração

- [ ] 4.1 Rodar `projeto autoteste`, `documentos conferir`, `dados conferir` e
  `projeto avaliar` e verificar que não há falha nova.

## Workflow follow-up

- Arquivar a change e sincronizar as specs.
- Decidir com o pesquisador se um retrato datado do relatório entra no relato (PRISMA).
