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
    aderência;
  - **calibração**: registros da executada que atendem à EB1 ÷ registros da executada, por
    base, pelo casamento local. É descritiva e sem limiar: a EB1 é caracterização, nunca
    exclusão;
  - **sensibilidade**: registros da sonda fora da executada ÷ registros da sonda, por base,
    sem limiar;
  - **fração elegível da diferença**: elegíveis ÷ registros classificados da amostra da
    diferença EB5 − EB4, com o método de amostragem e a faixa de decisão. O nome é
    deliberado: a medida não é recall. Ela é um limite superior da perda de elegíveis dentro
    da sonda;
  - **fidelidade da derivação**: divergência simétrica entre a EB2/EB3 derivadas e a execução
    direta, onde houver piloto; fora dele, "não medido";
  - **integridade**: retorno exibido contra registros lidos, coerência entre as expressões e
    cobertura de campo (registros sem resumo e sem palavras-chave).
- **O relatório não decide.** Ele mostra o que a regra do protocolo indica: aderência abaixo
  do limiar pede revisão da estratégia; a faixa de sensibilidade indica manter, reconsiderar
  ou "inconclusivo". A decisão continua sendo do pesquisador.
- **Um cálculo, duas leituras.** O relatório e `projeto avaliar` leem o mesmo cálculo de cada
  indicador; nenhum valor é calculado em dois lugares. `aderencia`, `conferencia` e
  `busca derivar` continuam como instrumentos de detalhe.
- **BREAKING — limiares no protocolo.** O protocolo ganha a tabela "Parâmetros de qualidade
  da busca", com limiar de aderência, faixa de sensibilidade e divergência máxima da
  fidelidade. O valor do protocolo prevalece, e o `config.toml` guarda o padrão. Isso
  **reverte** a regra da change arquivada `protocolo-busca-cinco-colunas` (2026-11-29), em
  que o protocolo não podia declarar a faixa. O motivo daquela regra era a extração frágil a
  partir da prosa das notas, e ele se resolve com a tabela própria, legível pela gramática. A
  regra de ajuste do conjunto-semente e a nota da EB4 passam a remeter à tabela, e o 80%
  deixa de ser lido da prosa.
- **A emenda do protocolo é do pesquisador.** A change entrega a gramática e a leitura da
  tabela. O preenchimento da tabela no `docs/protocolo_busca.md` e a entrada no histórico são
  feitos com o pesquisador.

O que a change **não** faz:

- não versiona o relatório: ele é saída regenerável. Um retrato datado para o relato
  (PRISMA) é decisão do pesquisador;
- não muda as fórmulas já especificadas de aderência, sensibilidade e fidelidade, nem a
  amostragem;
- não renomeia `aderencia` nem `conferencia`;
- não altera os valores dos limiares: 80%, [0,05; 0,15] e 0,10 só mudam de lugar.

## Capabilities

### New Capabilities

- `relatorio-de-indicadores`: o comando, os indicadores, a forma de cada linha (conjunto,
  numerador, denominador, limiar e origem, defasagem), a calibração e a leitura da regra sem
  decisão.

### Modified Capabilities

- `leitura-do-protocolo`: a faixa de sensibilidade, a divergência da fidelidade e o limiar
  de aderência são lidos da tabela "Parâmetros de qualidade da busca", com o padrão do
  `config.toml`. Sai o requisito "Faixa de sensibilidade vinda da configuração".
- `gramatica-do-protocolo`: a tabela nova no contrato.
- `interface-de-comando`: o subcomando `busca indicadores` e a chave `[saidas] indicadores`.
- `avaliacao-do-projeto`: as métricas do dossiê vêm do mesmo cálculo do relatório, e a
  calibração entra na tabela de índices.

## Impact

- Código: módulo novo do relatório em `src/rsl/busca/`, `__main__.py`, `leitura.py`,
  `gramatica.py`, `config.py`, `avaliacao/` e o autoteste.
- Protocolo: a tabela nova em `docs/protocolo_busca.md` e as remissões da regra de ajuste e
  da nota da EB4, como emenda do pesquisador.
- Configuração: o comentário de `[padroes]` no `config.toml` passa a dizer que o valor é
  padrão do protocolo.
- Documentos: `README.md`, o guia (índices da localização dos estudos e o passo de avaliar
  os resultados), a skill `avaliar-busca` e o catálogo.
