# Design

## Context

Ver `proposal.md` — Why. O que o código corrente impõe:

- O quadro é `linhas[idioma][rotulo]`, montado por `leitura.tabelas`. A conferência da linha
  esperada está em `coerencia.problemas_classificacao` e usa `termos.decisao.linhas_esperadas`.
- A duplicidade entre linhas é comparada por `markdown.normaliza` (caixa, acento, pontuação,
  espaço). A duplicidade dentro da célula não é comparada.
- `documentos conferir` separa reprovações (`coerencia.conferir`, que devolve `Problema` com
  código de saída) de relatos (`coerencia.relatos`, impressos sem reprovar).
- A consulta a instrumento já existe em `termos/validacao.py` e `termos/tematres.py`, com a
  regra de uma requisição por vez e parada em erro, 403, 429, 5xx ou captcha.

## Goals / Non-Goals

**Goals:**

- Fechar a lacuna de duplicidade dentro da célula e deixar explícita a duplicidade entre as
  três linhas.
- Alinhar a classificação das linhas à proveniência: só “Descritores” é afirmação de
  autoridade e, por isso, só ela reprova.
- Dar ao pesquisador uma recomendação de termos e versões pela interface, sem editar o
  protocolo.

**Non-Goals:**

- Não cria registro de conceitos nem arquivo novo.
- Não verifica correspondência semântica entre idiomas.
- Não altera o quadro, a STR, os procedimentos, os registros da validação nem a tabela de
  instrumentos.
- Não traduz nem escolhe: a recomendação propõe, o pesquisador decide.

## Decisions

### 1. Sem registro de conceitos

Alternativas consideradas: registro em `data/` (a proposta anterior), tabela no protocolo com
quadro gerado, marca de conceito na célula. Todas exigem uma estrutura nova para representar
a correspondência. A escolha é não ter estrutura: o quadro continua a fonte, e a conferência
compara o que ele já tem.

Rationale: o registro era uma segunda fonte do vocabulário e a maior parte da complexidade.
Sem ele, a correspondência semântica não é verificável — e é melhor declarar o limite do que
manter uma estrutura que promete o que não entrega. A conferência estrutural e a recomendação
cobrem o que é verificável.

### 2. Classificação híbrida

“Descritores correspondentes” é a única linha que afirma autoridade. Por isso, é a única
estrita: termo nessa linha sem `decisao_ReT = descritor` reprova; descritor decidido fora
dela também. “Termo livre” e “Termos sinônimos ou relacionados” são editoriais: a posição é a
declaração de proveniência do pesquisador, e a validação que a contradiz é relatada. “Termo
livre” é reservado ao ReT: a ferramenta não o recomenda, e o termo sem decisão não tem linha
imposta — a ausência de decisão não é uma decisão de “termo livre”. O estatuto de não
localização também deixa de se chamar “termo livre”: ele descreve a consulta, não a linha.
As linhas gravadas são migradas em `termos importar`, sem reconsulta.

Alternativas: manter a regra estrita (um termo de prática de busca sem relação no tesauro
reprova em “Sinônimos”) ou tornar as três linhas editoriais (permitiria apresentar termo como
descritor sem a consulta que o confirme). A primeira contraria a definição das linhas; a
segunda contraria a regra de autoridade. A híbrida preserva as duas.

### 3. Duplicidade por forma normalizada

A comparação usa `normaliza`, como a regra vigente entre linhas. A duplicidade incide em dois
níveis: dentro da célula (mesma faceta, idioma e linha) e entre as três linhas (mesma faceta e
idioma). A mesma forma em idiomas diferentes continua admitida, porque `thesaurus` em pt e em
en é legítimo; quando as linhas diferem entre idiomas, o caso vai ao relatório estrutural.

Efeito colateral assumido: `normaliza` remove acento, então `ontologia` e `ontología`
normalizam igual. Dentro do mesmo idioma isso é duplicidade; entre idiomas é relatório, com
as duas grafias exibidas. O código não decide que são o mesmo termo.

### 4. Conferência estrutural, não semântica

O relatório por faceta e idioma traz a contagem por linha, as células vazias e as formas
normalizadas que aparecem em linhas diferentes entre idiomas. Ele não pareia termos por
conceito: `fatores de rendimento escolar` e `educational environment` não são ligados, porque
a forma não os liga. A saída MUST declarar que a conferência é lexical, para que ninguém leia
o silêncio como ausência de problema.

### 5. Recomendação é sonda, não gravação

`termos recomendar` consulta os instrumentos `Automático` do idioma-alvo e as relações do
termo de origem, imprime candidatos com identificador, o tipo de cada relação (USE/UP, TG,
TE ou TR) e o grupo sugerido, e termina — o tipo importa porque USE/UP é outro rótulo do
mesmo conceito e TR é um conceito vizinho. O grupo sugerido é "Descritores correspondentes"
para o rótulo preferido e "Termos sinônimos ou relacionados" para USE/UP e TR; sem relação,
não há grupo sugerido, porque "Termo livre" é do ReT e a ferramenta não o recomenda. Não
grava o protocolo, não grava registro e não preenche decisão. A inclusão no quadro é ato do
pesquisador; o agente edita o `.md` só com autorização expressa. Depois de incluído, o termo
segue o caminho normal: `termos validar` evidencia a autoridade e `documentos conferir`
confere a linha.

Alternativa: gravar a recomendação num arquivo de pendências. Rejeitada porque o projeto já
tem `projeto pendencias` e porque a recomendação é uma consulta, não um estado.

### 6. Reprovação e relato nos lugares que já existem

A duplicidade e a classificação híbrida entram em `coerencia.conferir` (reprovam). A
conferência estrutural entra em `coerencia.relatos` (não reprova). Nenhum módulo novo é
necessário: a recomendação usa `termos/validacao.py`.

## Risks / Trade-offs

- **Semântica não verificada** → a conferência estrutural declara o limite na saída; a
  recomendação é o caminho para o pesquisador decidir a versão.
- **Falso positivo na duplicidade entre idiomas** → o relatório exibe as grafias e as linhas;
  não reprova, e a decisão é do pesquisador.
- **Normalização agressiva** → `ontologia`/`ontología` e `educação`/`educacion` caem na mesma
  forma; por isso a comparação entre idiomas é relatório, nunca reprovação.
- **Recomendação não medida** → se o instrumento do idioma-alvo não devolver candidatos a
  partir de um termo em pt, a saída não é “sem equivalente”; é preciso sondar antes do uso, e
  a ausência de candidato não vira decisão.
- **Classificação híbrida afrouxa a conferência** → a guarda de autoridade fica só em
  “Descritores”, que é onde ela importa; a divergência nas outras linhas continua visível no
  relatório.

## Migration Plan

1. Alterar a conferência da duplicidade e da classificação; rodar `documentos conferir` e
   conferir que o quadro corrente não passa a reprovar por engano.
2. Acrescentar a conferência estrutural aos relatos; conferir a saída no quadro corrente.
3. Implementar `termos recomendar`; sondar o instrumento antes do primeiro uso.
4. Revisar as duas skills e a ajuda do comando.

Rollback: as mudanças são de conferência e de comando; removê-las devolve o comportamento
anterior, sem migração de dados.

## Open Questions

- Nome do comando: `termos recomendar` (escolhido) ou `termos verter`. Deferível; a ajuda e a
  skill usam o mesmo nome.
- Formato de saída da recomendação: texto legível apenas, ou também `--json`. Deferível; não
  muda a conferência.
