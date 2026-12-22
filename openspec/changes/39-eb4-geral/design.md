# Design

## Context

Hoje o papel de cada expressão é deduzido da composição (`src/rsl/dominio/expressoes.py`,
`papeis_das_expressoes` e `papeis`):

- **executada**: a única com grupo `OR`;
- **controle**: a única formada só pelas âncoras;
- **específicas**: um grupo unitário além das âncoras;
- **gerais**: mais de um grupo além delas.

A prova exige "executada = ∪ específicas". A sensibilidade mede `controle − executada` sobre duas
exportações.

Há identificadores fixos no código:

- os trechos `uso_eb4`, `uso_eb5` e `nota_eb4`, localizados por `"EB4"`/`"EB5"`
  (`src/rsl/dominio/__init__.py:50-52`);
- mensagens de `src/rsl/busca/indicadores.py`;
- `src/rsl/avaliacao/registro.py:472`;
- os fixtures de 11 módulos do autoteste.

As specs citam EBn em 18 capacidades.

Decisões do pesquisador (2026-12-21):

- classe declarada por expressão, com exatamente uma geral;
- complementares derivadas localmente, com execução direta opcional para a fidelidade;
- sensibilidade voltada à precisão;
- escopo ampliado;
- nenhum EBn em requisito nem em script.

## Goals / Non-Goals

**Goals:** papel lido da classe; a álgebra e as métricas valem para qualquer número de
complementares; nenhum identificador de expressão no código, no autoteste ou nas specs.

**Non-Goals:** mais de uma geral; tornar obrigatória a execução das complementares; renomear
comando, chave ou caminho de `sensibilidade`; alterar valores de parâmetro.

## Decisions

### D1. Classe declarada

`classe` é campo obrigatório de `[[expressoes]]`, com domínio `geral` | `complementar`. O
domínio fica na gramática. Exatamente uma geral; zero, ou mais de uma, reprova a leitura.

Nenhum papel se deduz da composição. Saem a restrição a grupo `OR`, o critério "só âncoras" e os
papéis executada, controle, específicas e gerais. "Geral" passa a nomear só a classe.

Alternativa descartada: deduzir da composição. O papel ficaria preso a uma forma de expressão,
e uma emenda de estratégia exigiria mudança de código.

### D2. Álgebra por contenção na geral

A prova verifica duas relações sobre as combinações de facetas: cada complementar ⊆ geral, e
toda expressão é satisfazível. As deriváveis são as complementares.

A expressão de calibração é a complementar que exige todas as facetas, identificada pela
composição, sem id (`_expr_calibracao` já faz isso). Se não houver, o indicador sai
`não medido`.

### D3. Perda da restrição

Perda da restrição = registros únicos da geral que o casamento local não põe em nenhuma
complementar. É calculada sobre a exportação da geral, sem execução própria. Vale para qualquer
número de complementares; sem complementar, sai DADOS.

A perda herda a aproximação do casamento local. A divergência por faceta não âncora `true` na
classificação e a fidelidade das complementares a expõem.

Os nomes `--sensibilidade`, `[execucao] sensibilidade`, `sensibilidade` e
`amostra_sensibilidade` se mantêm.

### D4. Leitura da faixa

| Estimativa | Leitura |
| --- | --- |
| abaixo do limite inferior | `restrição admissível` |
| acima do limite superior | `manter a geral` |
| dentro da faixa | `inconclusivo` |

A regra só se aplica com o volume acima da `capacidade_filtragem`. No protocolo, a restrição
entra como degrau P5 da escada; com o escopo ampliado, adotá-lo é emenda de escopo.

### D5. Migração do registro e do protocolo

O `expressoes_busca.toml` ganha `classe` em cada expressão no bloco do protocolo. A gramática
exige numeração em sequência; por isso a geral recebe o id da expressão retirada (decisão do
pesquisador: reutilização aceita). O que nomeava a expressão retirada sai, e não se marca
`expurgada`:

- sondagens (`sondagens.toml`), no bloco 1, pelo apply: as da antiga conjunção das âncoras passam
  ao id da geral. As da expressão retirada que sustentam elemento de limite da base (comprimento,
  operadores, partição) ficam, como prova da capacidade: a expressão retirada é a geral acrescida
  de `(STR3 OR STR4)`, e a base que aceitou a consulta mais longa aceita a da geral. Ficam com o
  texto que mediram e sem apontar para a geral. As demais sondagens da expressão retirada saem.
  Os ids das sondagens não se renumeram: se a saída abrir lacuna na sequência, a sondagem fica,
  como as de limite (decisão do pesquisador);
- registro das execuções (`execucoes.toml`), passo do pesquisador: as execuções da expressão
  retirada são removidas; as da antiga conjunção passam ao id da geral, com o texto literal
  conferido pela vigência.

Até a migração do registro, as execuções antigas do id reutilizado têm texto diferente do da geral;
a conferência do registro real fica reprovada nesse intervalo. O apply ensaia a migração do
registro numa cópia em `/tmp`.

### D6. Escopo ampliado: redação proposta, sujeita à revisão do pesquisador

O apply aplica estes textos como estão, salvo emenda antes do bloco do protocolo.

- **`questao_geral`**: "Como os modelos conceituais, as ontologias e os demais sistemas de
  organização do conhecimento (P) estruturam e representam o domínio educacional (C) e, nele,
  as práticas do processo de ensino-aprendizagem e os fatores situacionais associados (C)?"
- **`estrutura`**: o Conceito passa a ser a representação do domínio educacional, com ênfase em
  práticas e fatores.
- **Inclusão temática**: "Estudos que propõem, especificam, aplicam ou avaliam modelos
  conceituais, ontologias ou demais sistemas de organização do conhecimento destinados a
  estruturar, representar ou integrar conceitos, relações ou propriedades do domínio
  educacional, tratem ou não das práticas do processo de ensino-aprendizagem e dos fatores
  situacionais associados à sua aplicação."
- **Justificativa**: QER1 sobre todo o corpus; QER2 e QER3 sobre o subconjunto com práticas ou
  fatores; o estudo sem nenhum dos dois é evidência direta da lacuna (QER4), constatada por
  comparação.
- **`titulo`**: "Representação do conhecimento do domínio educacional, com ênfase nas práticas
  educacionais e nos seus fatores situacionais: revisão sistemática de modelos conceituais,
  ontologias e outros sistemas de organização do conhecimento".
- **`tematica` e `abordagem`**: o domínio educacional entra como recorte geral; práticas e fatores
  passam a ser ênfase.
- **Expressões**: a prosa do protocolo pode citar identificadores, porque é dado, não código.
  Finalidade, modo e uso de cada expressão seguem a classe. As notas tratam da perda da
  restrição, da amostra, da lacuna dentro do corpus e da regra de D4.
- **Escada**: degrau P5, "exigir a composição de alguma complementar".

### D7. Nenhum identificador de expressão em código, autoteste ou spec

- **Código:** papéis e trechos vêm da classe. As mensagens nomeiam a expressão pelo id lido,
  nunca por literal.
- **Fixtures do autoteste:** montam os ids com o prefixo da gramática (`I_EXPRESSAO`) ou os leem
  da composição sintética.
- **Guarda:** o grupo `nomes-antigos` reprova `EB<dígito>` literal em `src/rsl/`. O caso é
  demonstrado reprovando com um literal plantado numa cópia.
- **Specs:** as specs principais só mudam na sincronização do arquivamento, por isso a guarda
  não as lê durante o apply. A conferência delas é `grep` sem resultado logo depois da
  sincronização, antes do commit do arquivamento.
- **Specs fora dos deltas desta change:** recebem deltas de limpeza no bloco 6. A troca é
  mecânica, de id por papel, com o contrato inalterado. Cenário de requisito MODIFIED mantém o
  título; o título que contém EBn vai a REMOVED + ADDED.

## Risks / Trade-offs

- **Volume da nova geral acima da `capacidade_filtragem`** → o valor não muda aqui; a decisão é
  do pesquisador.
- **Faixa de 5% a 15% calibrada para outro sentido** → apontada para revisão.
- **Perda inflada pelo casamento local** → D3.
- **Limpeza ampla das specs** → bloco próprio, mecânico, conferido pelo grep pós-sincronização (D7) e por
  `openspec validate`.
- **Specs arquivadas e changes antigas citam EBn** → ficam fora da guarda; são histórico.

## Migration Plan

1. Blocos 1 a 5: código, autoteste e protocolo; o bloco 1 já leva a geral a estratégias,
   avaliação, sondagens e procedimentos, para o autoteste aprovar a cada bloco.
2. Bloco 6: limpeza das specs.
3. Bloco 7, passo do pesquisador: migração do registro (D5) e conferência por `buscas validar`.

Reversão: revert da branch antes do merge.
