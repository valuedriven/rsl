# Design

## Context

O arquivo de sensibilidade e a visão de leitura (`tmp/leitura_sensibilidade_<base>.md`) já
saem da mesma lista `notas` em `src/rsl/busca/sensibilidade.py`: a entrada *i* do TOML e a
seção *i* da visão estão na mesma ordem. `tmp/` é `[dados] temporarios`, fora do controle de
versão. Hoje o TOML carrega o texto do resumo e o apaga ao classificar; a visão carrega o
mesmo texto. Ver `proposal.md` para a motivação.

## Goals / Non-Goals

**Goals:**
- Fazer `resumo` apontar para a visão de leitura, sem texto versionado.
- Manter o link depois da classificação e remover a pilha que cobrava a remoção.
- Regravar os 4 arquivos preservando `elegivel`, `facetas` e `nota`.

**Non-Goals:**
- Seleção da amostra, ordem de leitura, classificação por faceta e demais saídas.
- Refatoração de diretórios e novo formato de visão de leitura.

## Decisions

1. **Alvo do link: a visão de leitura por base.** O TOML e a visão são gerados da mesma
   `notas`, então a seção *i* corresponde à entrada *i*; o pesquisador abre a visão uma vez e
   acompanha em paralelo. Alternativas: âncora por entrada (frágil, o título muda), um
   arquivo por entrada (acrescenta uma abertura por entrada e cerca de 116 arquivos) e um
   formato novo por chave (sem ganho sobre a visão). A visão já existe e é regenerável.
2. **Link em toda entrada de `[[amostra]]`, classificada ou não.** O link é pequeno e não
   carrega conteúdo licenciado; a regra de apagar deixa de existir. `[[fora_da_amostra]]`
   continua sem `resumo`, porque a chave não está na visão.
3. **O link é gerado, não lido como conteúdo.** A leitura não confere o destino: em outro
   clone o arquivo não existe até a regeração. A garantia fica na gravação, que usa o
   caminho de `[saidas] leitura_sensibilidade` da base e o grava relativo à raiz.
4. **Remover a pilha inteira de cobrança.** `dados conferir --indice`, `problemas_indice`, o
   gancho `.githooks/pre-commit` e o caso de autoteste saem, em vez de ficarem dormentes:
   sem texto no índice, não há o que conferir.
5. **Gravar a visão antes do TOML.** Assim o link recém-gravado não aponta para arquivo que
   ainda não existe se a gravação da visão falhar.

## Risks / Trade-offs

- **Link morto em outro clone** → aceito: o resumo nunca foi versionado e a visão é
  regenerada pelo mesmo comando; o link é apoio local, não prova de conteúdo.
- **Arquivo antigo com texto inline** → a regravação o troca pelo link; a classificação é
  preservada por chave.
- **Link repetido em todas as entradas** → inofensivo; o campo documenta onde ler, não um
  ponteiro único.
- **wos sem resumo** → o link continua válido e a visão marca `_(sem resumo)_`.

## Migration Plan

1. Aplicar a mudança no código e nos documentos.
2. Rodar `conferencia sensibilidade <base>` para brapci, eric, scopus e wos; conferir que
   `elegivel`, `facetas` e `nota` das 53 da scopus permanecem.
3. Remover `.githooks/` e versionar os 4 TOMLs regravados.
4. Reverter é restaurar os TOMLs e o código anteriores; o texto do resumo nunca esteve no
   versionamento, então não há dado a recuperar.
