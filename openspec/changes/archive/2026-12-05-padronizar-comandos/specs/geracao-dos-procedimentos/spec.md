# Spec Delta

## MODIFIED Requirements

### Requirement: Ensaio antes de gravar
`busca gerar [<base>]` SHALL exibir a diferença entre o procedimento gravado e o
gerado, por base e por seção. A diferença inclui os termos a acrescentar e a retirar em cada
bloco e as formas da flexão com a sua origem. O ensaio MUST sair com REPROVADO quando há
diferença, e não grava. Sem sigla, o comando age sobre todas as bases da tabela do
protocolo.

#### Scenario: Ensaio com diferença
- **WHEN** a fonte da WoS acabou de ganhar uma variante em `variantes.md`
- **THEN** `busca gerar wos` mostra a subseção acrescentada, não grava e sai com
  REPROVADO

### Requirement: Procedimento editado à mão reprova
`documentos validar` SHALL gerar em memória o procedimento de cada base e reprovar a base
cujo arquivo gravado difere. A reprovação nomeia a base, a primeira linha divergente e
`busca gerar <base> --gravar` como correção. As demais bases não são afetadas.

#### Scenario: Termo acrescentado à mão
- **WHEN** alguém acrescenta à mão um termo ao bloco de EB4 do procedimento da Scopus
- **THEN** `documentos validar` reprova a Scopus, nomeando a linha e `busca gerar
  scopus --gravar`; as demais bases passam

#### Scenario: Prosa editada no procedimento
- **WHEN** alguém corrige uma ressalva diretamente no procedimento da WoS
- **THEN** `documentos validar` reprova a WoS; a correção tem de ir a `ressalvas` na fonte
