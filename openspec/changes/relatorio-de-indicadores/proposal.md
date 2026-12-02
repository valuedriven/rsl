# Proposal

## Why

Os indicadores de qualidade da busca já se calculam, mas em quatro comandos, cada um com a
sua saída:
- `aderencia medir`: aderência ao conjunto-semente, no terminal;
- `busca derivar`: contagens das expressões derivadas, em `tmp/contagens_busca.csv`;
- `conferencia fidelidade`: divergência da derivação local, num CSV por base e expressão;
- `conferencia sensibilidade`: perda da sonda e fração elegível da amostra, no terminal e em
  `analise/`.

Não há um relatório que reúna, por base e na união, o valor, o conjunto medido, o
numerador, o denominador, o limiar e a sua origem. O passo 8 do fluxo ("calcular
indicadores de qualidade") não tem saída própria. A calibração (EB1 dentro da EB4) é
contada, mas não é apresentada como indicador.

Os limiares de decisão também estão divididos. O de aderência (80%) está no protocolo. A
faixa de sensibilidade e a divergência da fidelidade existem só no `config.toml`. Decisão
do pesquisador de 2026-12-01: limiares no protocolo, com padrão no `config.toml`.

Esta é a terceira das três changes da reestruturação do processo de busca. Depende de
`buscas-por-base` e de `superficie-da-busca`.

## What Changes

- **Novo comando `busca indicadores [<sigla>]`**: calcula e grava o relatório de
  indicadores, saída regenerável em `[saidas] indicadores` (`tmp/indicadores_busca.md`), e o
  imprime. Cada indicador traz:
  - base, ou a união;
  - conjunto medido e execuções lidas, com data e com o aviso de defasagem quando o texto
    registrado difere do vigente;
  - numerador, denominador e valor;
  - intervalo, quando houver;
  - limiar e origem (protocolo ou padrão do `config.toml`);
  - leitura da regra do protocolo.
- **Indicadores do relatório**:
  - **aderência ao conjunto-semente**: sementes recuperadas pela executada ÷ sementes
    indexadas na base, por base e na união, com intervalo de Wilson a 95% e o limiar de
    aderência. O denominador por base são as sementes indexadas na base, e não o conjunto
    inteiro, como diz hoje a tabela de índices do guia;
  - **calibração**: registros da executada que atendem à EB1 ÷ registros da executada, por
    base, pelo casamento local. É descritiva e sem limiar: a EB1 é caracterização, nunca
    exclusão;
  - **sensibilidade**: registros da sonda fora da executada ÷ registros da sonda, por base,
    sem limiar;
  - **fração elegível da diferença**: elegíveis ÷ registros classificados da amostra da
    diferença EB5 − EB4, com intervalo de Wilson a 95%, o método de amostragem e a faixa de
    decisão. O nome é deliberado: a medida não é recall. Ela estima a fração elegível da perda
    **dentro da sonda** e não mede a perda de elegíveis fora de STR1 AND STR2. Para a perda
    total, é no máximo um limite inferior. Decisão do pesquisador de 2026-12-01: a leitura da
    faixa usa a estimativa **e o intervalo**. Só se lê "manter" ou "reconsiderar" quando o
    intervalo inteiro fica de um lado do limite; no resto, "inconclusivo";
  - **fidelidade da derivação**: divergência simétrica entre a EB2/EB3 derivadas e a execução
    direta, onde houver piloto; fora dele, "não medido";
  - **fração cega**: registros da exportação sem resumo e sem palavras-chave ÷ registros da
    exportação, por base, com o limiar `fracao_cega`. Decisão do pesquisador de 2026-12-01:
    o limiar entra na tabela de parâmetros. O nome evita a colisão com a verificação
    `cobertura_campo` da rubrica (critério B04), que mede outra coisa: a cobertura dos termos
    nos blocos de cada base;
  - **integridade**: retorno exibido contra registros lidos e as relações de continência
    entre expressões **executadas** (executada ⊆ sonda; no piloto, EB2/EB3 diretas ⊆
    executada). A relação de uma expressão derivada localmente é verdadeira por construção e
    não conta como verificada.
- **O relatório não decide.** Ele mostra o que a regra do protocolo indica: aderência abaixo
  do limiar pede revisão da estratégia; a faixa de sensibilidade indica manter, reconsiderar
  ou "inconclusivo", pelo intervalo. A decisão continua sendo do pesquisador.
- **Um cálculo, duas leituras.** O relatório e `projeto avaliar` leem o mesmo cálculo de cada
  indicador; nenhum valor é calculado em dois lugares. `aderencia`, `conferencia` e
  `busca derivar` continuam como instrumentos de detalhe.
- **Calibração na rubrica.** Decisão do pesquisador de 2026-12-01: a calibração entra em
  `docs/avaliacao.toml` como critério de medida sem limiar. Ela é exibida e não pesa no
  índice. A rubrica é do pesquisador, e a linha entra com o aceite dele.
- **BREAKING — limiares no protocolo.** O protocolo ganha a tabela "Parâmetros de qualidade
  da busca", com limiar de aderência, faixa de sensibilidade, divergência máxima da
  fidelidade e fração cega máxima. O valor do protocolo prevalece, e o `config.toml` guarda o padrão. Isso
  **reverte** a regra da change arquivada `protocolo-busca-cinco-colunas` (2026-11-29), em
  que o protocolo não podia declarar a faixa. O motivo daquela regra era a extração frágil a
  partir da prosa das notas, e ele se resolve com a tabela própria, legível pela gramática. A
  regra de ajuste do conjunto-semente, a coluna "Uso dos resultados" da EB4 e da EB5 e a
  nota da EB4 passam a remeter à tabela. O 80% deixa de ser lido da prosa, e percentual
  nesses quatro trechos reprova, porque seria uma segunda fonte.
- **A emenda do protocolo é do pesquisador.** A change entrega a gramática e a leitura da
  tabela. O preenchimento da tabela no `docs/protocolo_busca.md` e a entrada no histórico são
  feitos com o pesquisador.

O que a change **não** faz:

- não versiona o relatório: ele é saída regenerável. Um retrato datado para o relato
  (PRISMA) é decisão do pesquisador;
- não muda as fórmulas já especificadas de aderência, sensibilidade e fidelidade, nem a
  amostragem;
- não renomeia `aderencia` nem `conferencia`;
- não altera os valores dos limiares: 80%, [0,05; 0,15] e 0,10 só mudam de lugar. A
  fração cega não tem valor hoje: o valor é decisão do pesquisador, pendente (ver design,
  Open Questions);
- não altera o critério B04 (`cobertura_campo`) da rubrica.

## Capabilities

### New Capabilities

- `relatorio-de-indicadores`: o comando, os indicadores, a forma de cada linha (conjunto,
  numerador, denominador, limiar e origem, defasagem), a calibração e a leitura da regra sem
  decisão.

### Modified Capabilities

- `leitura-do-protocolo`: a faixa de sensibilidade, a divergência da fidelidade e o limiar
  de aderência são lidos da tabela "Parâmetros de qualidade da busca", com o padrão do
  `config.toml`. Sai o requisito "Faixa de sensibilidade vinda da configuração", e a
  validação do padrão passa a "Protocolo sobrescreve o padrão da configuração". Percentual
  nos trechos que remetem à tabela reprova.
- `gramatica-do-protocolo`: a tabela nova e os trechos que remetem a ela no contrato.
- `interface-de-comando`: o subcomando `busca indicadores` e a chave `[saidas] indicadores`.
- `avaliacao-do-projeto`: as métricas do dossiê vêm do mesmo cálculo do relatório, e a
  verificação `calibracao` passa a existir, para a rubrica citá-la.

## Impact

- Código: módulo novo do relatório em `src/rsl/busca/`, `__main__.py`, `leitura.py`,
  `gramatica.py`, `config.py`, `avaliacao/` e o autoteste.
- Protocolo: a tabela nova em `docs/protocolo_busca.md` e as remissões da regra de ajuste e
  da nota da EB4, como emenda do pesquisador.
- Configuração: o comentário de `[padroes]` no `config.toml` passa a dizer que o valor é
  padrão do protocolo, e entra o padrão `fracao_cega`, com o valor que o pesquisador
  decidir.
- Rubrica: um critério de calibração em `docs/avaliacao.toml`, com o aceite do pesquisador.
- Documentos: `README.md`, o guia (índices da localização dos estudos e o passo de avaliar
  os resultados), a skill `avaliar-busca` e o catálogo.
