# Design

## Context

Ver `proposal.md` — Why. Estado que condiciona a abordagem:

- `[saidas] pasta = "data"`; as saídas são resolvidas por `config.saida(chave, ...)`, e a
  sensibilidade é uma delas. `conferencia sensibilidade` já preserva `elegivel` por chave ao
  regravar, mas descarta sem aviso a classificação de chave que saiu da perda.
- `config.py` só confere que `[dados] execucoes` (e os caches das sementes) ficam dentro de
  `[dados] temporarios`; `[saidas]` não é conferida.
- `historico.md` e `pendencias.json` não são chaves de `[dados]`: nenhum código os lê.
- A evidência dos termos é um arquivo `<instrumento>/<16 hex>.json` por chave, com `chave`,
  `recuperado_em` e `payload`; a linha técnica aponta o arquivo em `arquivo_evidencia`, e
  `termos/registro.py` calcula o caminho esperado e expurga o que não pertence a chave
  alguma, preservando pastas reservadas.
- O resultado de sondagem traz `evidencia` (caminhos) e `observacao`; `sondagens registrar`
  exige `--evidencia` com arquivo existente, e `dados.evidencias_orfas` relata o arquivo não
  citado. As transcrições em Markdown têm formas variadas: tabelas com colunas diferentes e
  notas em prosa.
- A sonda de idiomas do TBCI foi gravada à mão; `termos sondar` não grava nada.

## Goals / Non-Goals

**Goals:**
- cada natureza de arquivo com um lugar, e a configuração reprovando a chave fora dele;
- a pasta dos registros fechada por uma lista declarada, não por uma lista de exceções;
- a evidência dos termos e das sondagens sem arquivo à parte que possa divergir do registro;
- migração sem perda: nada se apaga antes de conferido contra o destino.

**Non-Goals:**
- mudar o cálculo da sensibilidade, da fidelidade, da anatomia ou da derivação: só o lugar
  das saídas muda, e o conteúdo continua byte a byte;
- ampliar `termos sondar` para gravar a sonda de instrumento, ou guardar sonda de instrumento
  no resultado técnico;
- reconsultar termos ou refazer sondagens: a migração usa só o que já está no disco.

## Decisions

### D1. Configuração: uma seção por natureza

```toml
[dados]
pasta = "data"                 # nova: a pasta dos registros, fechada (D2)
reservados = ["historico.md", "pendencias.json"]   # nova, relativos a `pasta`
# `evidencia` sai (reprova, com mensagem)

[saidas]
pasta = "tmp"                  # dentro de [dados] temporarios, ou reprova
# `sensibilidade` sai (reprova, nomeando [analise] sensibilidade)

[analise]                      # nova
pasta = "analise"              # versionada: reprova dentro de temporarios ou no .gitignore
sensibilidade = "sensibilidade_{base}.csv"
```

O acesso ao arquivo de sensibilidade passa a ser `config.analise("sensibilidade", base=...)`,
e `saida("sensibilidade")` deixa de existir. Assim, a garantia "o juízo não se grava fora de
`analise/`" é por construção: o único caminho que o código conhece para a sensibilidade é o
de `[analise]`, e a configuração não aceita `[analise] pasta` não versionada.

Alternativa: manter `sensibilidade` em `[saidas]` com uma pasta por chave. Rejeitada porque
deixaria `[saidas]` com duas naturezas e a regra "tudo de `[saidas]` em `tmp/`" com exceção.

### D2. Pasta dos registros fechada

O conjunto admitido é: o caminho resolvido de cada chave de `[dados]` que cai dentro de
`[dados] pasta`, mais `[dados] reservados`. `dados conferir` percorre `[dados] pasta`
recursivamente e reprova arquivo fora do conjunto e pasta que não contenha arquivo admitido.
Chave cujo arquivo ainda não existe (as *sob demanda*) não reprova.

`reservados` fica na configuração, e não no código, porque o nome desses arquivos é decisão
do projeto, e o `README.md` já os nomeia. Alternativa: transformar `historico` e
`pendencias` em chaves de `[dados]`. Rejeitada nesta change porque nenhum código os lê; uma
chave sem leitor é configuração morta.

A conferência nova reprova primeiro sobre a árvore atual, antes da migração: tem de nomear
`data/leitura_sensibilidade_wos.md`, as saídas e as transcrições. Essa é a demonstração de
que ela reprova o defeito que a motivou.

### D3. Evidência dos termos embutida

A linha técnica troca `arquivo_evidencia` por `evidencia`, um objeto com `recuperado_em` e
`payload` do arquivo atual; `chave` não se repete, porque a linha já tem faceta, idioma,
termo e instrumento. A reconsulta substitui o objeto; a linha reaberta o mantém; a linha que
sai o leva. Saem de `termos/registro.py` o cálculo do caminho esperado, o expurgo e a lista de
pastas reservadas; a leitura reprova com DADOS a linha que ainda traga `arquivo_evidencia`,
para que nenhum resultado técnico antigo passe sem migração.

Custo aceito: o JSON passa a ter a ordem de grandeza do que hoje ocupam as pastas por
instrumento, e o diff de uma reconsulta mostra a resposta inteira. Alternativa: um arquivo por
instrumento. Rejeitada porque mantém um segundo arquivo a sincronizar com a linha.

### D4. Sonda de idiomas do TBCI expurgada

O arquivo sai sem cópia, por decisão do pesquisador de 2026-11-29: nenhum comando o produz, e
a PD04 já descreve o que ele mostra. O resultado técnico não ganha vetor de sondas; se a PD04
pedir nova sonda, ela se faz quando a pendência for tratada. A PD04 deixa de citar o arquivo
no campo `origem`, e o resto do texto dela não muda.

### D5. Sondagem: o resultado é a evidência

- `consultas[k]` ganha `mensagem` opcional, preenchida por `--mensagem <k> <texto>`.
- `exportacao` opcional: `{"arquivo": <relativo a temporarios>, "sha256": ...,
  "registros": n, "com_titulo": n, "com_resumo": n, "com_palavras_chave": n, "com_doi": n}`.
  O comando calcula tudo do arquivo, com o leitor de RIS das análises; o pesquisador não
  informa contagem.
- `--evidencia` deixa de ser opção válida e sai com USO, com mensagem que remete ao novo
  modelo. Recusar, em vez de ignorar em silêncio, evita que um roteiro antigo pareça ter
  registrado evidência.
- `dados conferir` confere o SHA-256 só quando o arquivo existe; no clone, a ausência é o
  estado esperado.
- Sai `dados.evidencias_orfas`; `sondagens.exige_evidencia` vira a recusa de `--evidencia`,
  e o nome da validação que o autoteste desliga muda junto.

Isso reverte em parte a D2 de `recursos-das-sondagens` (evidência obrigatória), por decisão do
pesquisador de 2026-11-29: o que a transcrição trazia já está no resultado, e o que não
estava (mensagem da interface) ganha campo.

### D6. Migração das transcrições por script descartável

Um script de migração em `tmp/`, fora de `src/`, porque roda uma vez e não é comportamento do
sistema. Para cada `.md` citado:

1. extrai das tabelas cada par (consulta, retorno), qualquer que seja a coluna extra (`Papel`,
   `Sondagem`), normalizando separador de milhar;
2. compara com as `consultas` dos resultados que citam o arquivo;
3. lista, por arquivo, o que falta no resultado, o que diverge e o texto que não é tabela
   (mensagens, notas de leitura);
4. não apaga nada.

O texto fora de tabela vai para `observacao`, acrescentado ao que ela já tem, por decisão do
pesquisador de 2026-11-29: o trecho que nomeia uma sondagem vai só para ela, o restante para
todas as que citam o arquivo. A separação em `mensagem` não se faz na migração; o campo serve
aos registros novos. Só a divergência de consulta ou de retorno espera decisão do
pesquisador. A gravação passa por `sondagens registrar` (substituição da mesma sondagem, com a mesma data e o mesmo
`id`), e não por edição à mão. Só depois de o relato não ter divergência os `.md` são
removidos. Alternativa: parser permanente em `src/`. Rejeitada: o formato não se repete
depois desta change.

Decisões do pesquisador de 2026-11-29, sobre o relato do script: as divergências que restam
(linhas e notas de rodadas depois refeitas, células que descrevem a consulta em vez de a
transcrever, anotação do filtro da página dentro da célula) são aceitas, e as notas de rodada
refeita vão para a `observacao` do resultado vigente da sondagem que nomeiam, com a origem;
o conteúdo de tabela fora dos pares (mensagem na célula de retorno, colunas de observação,
tabela de medidas) também vai para a `observacao` da sua sondagem. Como dois resultados têm id
migrado com sufixo, `sondagens registrar` passa a manter, na substituição da mesma data, o id
da entrada vigente.

### D7. Regravação da sensibilidade relata o juízo descartado

Antes de regravar, o comando compara as chaves classificadas do arquivo atual com a perda
nova e imprime as que saíram, com o valor de `elegivel`. O arquivo é regravado sem elas; o
valor anterior fica no histórico do git, porque o arquivo é versionado. Alternativa: recusar a
regravação. Rejeitada: a perda muda legitimamente quando a executada muda, e a recusa
travaria a análise sem proteger nada que o git já não proteja.

### D8. Campo `evidencia` retirado do roteiro

Por decisão do pesquisador de 2026-11-29, `CampoFonte(T_SONDAGENS, "evidencia", ...)` e
`CampoFonte(T_RES_SONDAGEM, "evidencia", ...)` saem de `gramatica.py`. A fonte que ainda o
traga reprova com PROTOCOLO_ILEGIVEL pela regra existente de campo desconhecido
(`fonte.py`), sem mecanismo novo; a mensagem passa a dizer que o campo foi retirado. No
resultado de sondagem, a reprovação do campo `evidencia` entra em `dados conferir`, porque o
arquivo de sondagens não passa por essa regra. `procedimentos.py` deixa de emitir "Evidência a registrar". O que o campo
dizia de útil ("com a mensagem visível", "o arquivo exportado") já está em `observar` ou passa
a ele, quando faltar, na revisão de cada fonte. Alternativa: reescrever o campo como "o que
registrar". Rejeitada pelo pesquisador.

## Risks / Trade-offs

- [O JSON do resultado técnico cresce e o diff da reconsulta fica longo] → aceito (D3); a
  leitura humana se faz pelo arquivo de decisões e por `termos`, não pelo JSON.
- [Clone sem as exportações de sondagem] → o hash e as contagens ficam no resultado, e a
  conferência feita sobre o arquivo está nas contagens; reobter o arquivo exige refazer a
  exportação na base.
- [A migração das transcrições perde nota de leitura] → nenhuma remoção antes do relato sem
  divergência (D6); o texto fora de tabela vai inteiro para `observacao`, e a nova
  execução do script confere que nada ficou de fora.
- [Classificação descartada na regravação passa despercebida] → relato explícito (D7) e
  histórico do git.
- [Scripts ou skills que ainda leem `data/registros.csv` ou `data/ordem_triagem.csv`] → a
  varredura das tarefas procura os nomes em `src/`, `.agents/skills/`, `docs/` e `README.md`;
  os caminhos vêm de `[saidas]`, e a conferência nova reprova o arquivo que reaparecer em
  `data/`.
- [`termos/registro.py` com pastas reservadas compartilhadas] → com `[dados] evidencia`
  retirada, a lista de pastas reservadas sai inteira; o autoteste dela é substituído pelos
  casos da evidência embutida.

## Migration Plan

1. Implementar a configuração (D1) e a pasta fechada (D2); rodar `dados conferir` e confirmar
   que reprova as saídas, a leitura e as transcrições.
2. Gerar as saídas com `[saidas] pasta = "tmp"` e conferir, para cada uma, igualdade byte a
   byte com a de `data/`; remover as de `data/`.
3. Mover `sensibilidade_<base>.csv` para `analise/` com `git mv`; rodar `conferencia
   sensibilidade` nas duas bases e confirmar o arquivo inalterado (53 classificações da
   Scopus).
4. Evidência dos termos: copiar cada arquivo para `evidencia` da linha que o cita; conferir a
   igualdade do conteúdo (JSON canônico); remover as pastas por instrumento; remover
   `instrumentos/` sem cópia e tirar a citação dele da `origem` da PD04.
5. Sondagens: mover os dois `.ris` para `tmp/sondagens/<sigla>/` e registrar `exportacao` por
   `sondagens registrar`; rodar o script de D6, resolver as divergências com o pesquisador,
   remover os `.md` e a chave `evidencia` dos resultados.
6. Remover `data/leitura_sensibilidade_wos.md` e `[dados] evidencia`; `dados conferir`,
   `documentos conferir` e `projeto autoteste` sem reprovação.
7. README, skills e catálogo.

Retorno: `git revert` do commit da change restaura código, configuração e arquivos
versionados. Os `.ris` nunca estiveram no git; a migração os move, não os apaga.
