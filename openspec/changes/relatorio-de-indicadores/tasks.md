# Tasks

## 1. Pré-condições e limiares no protocolo

- [ ] 1.1 Conferir que `buscas-por-base` e `superficie-da-busca` estão arquivadas e
  revalidar esta change com `openspec validate relatorio-de-indicadores --strict`, ajustando
  o delta de "Ponto de entrada único" ao texto arquivado.
- [ ] 1.2 Declarar na gramática a tabela "Parâmetros de qualidade da busca" (D3) e fazer
  `leitura.py` lê-la com precedência sobre `[padroes]`, reprovando valor ilegível, faixa
  invertida, parâmetro desconhecido e percentual na linha da regra de ajuste (D4); verificar
  com os casos de `leitura-do-protocolo`, cada um falhando com a validação desligada, e com
  `configuracao mostrar` exibindo a origem `protocolo`.
- [ ] 1.3 Redigir e apresentar ao pesquisador o texto da emenda: a tabela com os três valores
  vigentes (80%, 5% a 15%, 10%) e as remissões da regra de ajuste, da nota da EB4 e da coluna
  "Uso dos resultados" da EB5. Com o aceite, aplicar ao `docs/protocolo_busca.md` e registrar
  a emenda em `data/historico.md`. Verificar com `documentos conferir` sem reprovação e com
  `configuracao mostrar` dando os mesmos valores de antes.
- [ ] 1.4 Atualizar o comentário de `[padroes]` no `config.toml` (o valor é padrão do
  protocolo), com o aceite do pesquisador, porque o arquivo é dele; verificar com
  `configuracao mostrar`.

## 2. Cálculo único

- [ ] 2.1 Criar `src/rsl/busca/indicadores.py` (D1), chamando as funções existentes de
  aderência, derivação, fidelidade e sensibilidade, com a calibração (D2), a integridade, a
  união, `não medido`, `parcial` e `defasado`; verificar com os casos de autoteste de
  `relatorio-de-indicadores`, cada um falhando com o cálculo ou a marca desligada.
- [ ] 2.2 Ligar `avaliacao/registro.py` ao módulo único, acrescentando a calibração.
  Comparar o dossiê de `projeto avaliar --json` antes e depois sobre os dados atuais e
  registrar as diferenças no relato; verificar com o caso "Mesmo valor nos dois relatórios".

## 3. Comando e relatório

- [ ] 3.1 Acrescentar `[saidas] indicadores` à configuração e ao esquema, com recusa da chave
  ausente; verificar com os casos de `interface-de-comando`.
- [ ] 3.2 Criar `busca indicadores [<sigla>]`, com gravação atômica em `[saidas] indicadores`
  na forma de D5, sem rede nem Zotero; verificar com o autoteste que bloqueia `urllib` e com
  a execução sobre os dados atuais, que mostra aderência e sensibilidade `defasado` onde PD31
  se aplica.
- [ ] 3.3 Atualizar o guia (tabela "Índices da localização dos estudos" e o passo "Avaliar
  a pertinência e a relevância dos resultados", com `busca indicadores` como script
  principal), a skill `avaliar-busca` e o README; regenerar com `catalogo gerar --gravar` e
  verificar que ele não reprova.

## 4. Integração

- [ ] 4.1 Rodar `projeto autoteste`, `documentos conferir`, `dados conferir` e
  `projeto avaliar` e verificar que não há falha nova.

## Workflow follow-up

- Arquivar a change e sincronizar as specs.
- Decidir com o pesquisador se um retrato datado do relatório entra no relato (PRISMA).
