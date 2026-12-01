# Proposal

## Why

Os termos dos outros idiomas do quadro deveriam ser **versões** dos termos da língua nativa
(a primeira coluna de idiomas), isto é, o termo que designa o mesmo conceito na outra língua,
e não a tradução palavra a palavra. Hoje nada no passo produz nem confere essa versão:

- a fase de outros idiomas parte de qualquer idioma, só de termo consultado com
  recomendação, e casa grafias entre tesauros de línguas diferentes;
- nenhum instrumento declarado liga o `pt` a `en` ou `es` pelo conceito (TBCI e Brased são
  monolíngues);
- a busca nos vocabulários controlados corre com o quadro incompleto. Hoje ficam vazias as
  células `en` de "Termos sinônimos ou relacionados" dos quatro CTs, e as `es` dessa linha
  em CT1 e CT2.

## What Changes

- **Versão proposta pelo agente.** A skill `estabelecer-controle-terminologico` passa a
  conduzir a versão de cada termo da língua nativa, de qualquer das três linhas, para os
  demais idiomas. A versão parte do conceito e não da palavra, e cada proposta declara o grau
  de equivalência (exata, parcial ou sem equivalente). A proposta é apresentada na conversa
  e não é gravada.
- **Conferência efêmera `termos validar --versao FACETA IDIOMA TERMO...`.** Consulta os
  candidatos nos instrumentos `Automático` da faceta no idioma-alvo, com as mesmas regras da
  busca: ordem da tabela, parada no primeiro descritor, pré-checagem e interrupção por fonte
  externa. Para cada candidato, imprime a linha sugerida:
  - descritor: "Descritores correspondentes";
  - USE/UP: "Termos sinônimos ou relacionados";
  - sem casamento exato: nenhuma linha sugerida, com as sugestões por prefixo só como
    informação.

  Não grava o registro nem o protocolo.
- **"Termo livre" sem recomendação em nenhum idioma.** É linha de inteira responsabilidade do
  pesquisador; nem a skill nem o `--versao` sugerem termo para ela.
- **BREAKING. `--gravar` em duas etapas.**
  - A etapa 1 é a do quadro completo: consistência, padronização e completude de idiomas.
  - A etapa 2 é a dos vocabulários controlados: busca, outros idiomas, gravação e aplicação
    ao quadro.
  - Com pendência na etapa 1, o `--gravar` lista as pendências e termina com REPROVADO,
    sem rede, sem gravar o registro e sem tocar no protocolo, aguardando o ReT.
- **O que bloqueia a etapa 1:**
  - reprovação da consistência do quadro (repetição, linha única, atribuição única); a que
    depende do registro, como a dessincronia que a versão recém-incluída causa, não bloqueia,
    porque a etapa 2 a corrige;
  - célula vazia num idioma que não é o nativo, numa linha em que o nativo tem termo, o que
    inclui a linha "Termo livre".

  A padronização não bloqueia: continua só proposta.
- **Marcador "sem equivalente" na célula.** O ReT libera a célula vazia incluindo a versão ou
  pondo nela o marcador declarado na gramática. O marcador é decisão do ReT e não é termo:
  não entra na STR, no registro nem na padronização. Marcador ao lado de termo, ou na coluna
  nativa, reprova a leitura.
- **Completude lexical, por célula.** A trava não pareia termos. Uma célula preenchida não
  garante que cada termo nativo tenha versão nela, e a listagem declara esse limite.
- **Quadro na forma sem flexão.** A padronização recomenda a forma base de todo termo
  flexionado, e não só do plural entre singulares; o `--versao` faz o mesmo com o candidato.
  O plural é derivado por base, na composição de cada base (adaptador e procedimento). A
  sincronia dos procedimentos com o quadro é de `documentos conferir`, e não de `termos
  validar`.
- A fase de outros idiomas (fase 3) fica **intacta**, com o requisito que a descreve.

O que a change **não** faz:

- não grava propostas de versão nem guarda rastreabilidade delas;
- não usa evidência de uso (sementes ou bases). Recomendações a partir das sementes ficam para
  as skills de semente, e só para a linha de sinônimos;
- não altera o quadro nem as STRs por si: a inclusão da versão é ato do pesquisador;
- não muda a consulta ao TemaTres, a precedência, o congelamento nem a linha esperada.

- **Dois comandos (revisão de 2026-12-01).** `termos validar` faz a etapa 1 e a listagem, sem
  rede; o `--gravar` dele sincroniza o registro sem busca. `termos buscar` faz a etapa 2: o
  `--gravar` consulta sob a trava, o `--sugerir` dá os candidatos dos instrumentos para a
  célula pendente, e o `--versao` passa a ele.
- **Listagem por bloco de verificação** (consistência do quadro, sincronia do registro,
  validação nos instrumentos), depois por CT e termo, cada ocorrência com a sugestão. A célula pendente
  recebe a sugestão do registro (tabela órfã do mesmo CT e idioma) e a indicação do
  `--sugerir`.
- **Termo livre nativo com sinônimos nas demais línguas** na fase de outros idiomas.
- **Caixa baixa** priorizada no quadro: recomendada na padronização e aplicada à adoção e
  à substituição.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `interface-de-comando`: `termos buscar` entra na lista de subcomandos canônicos.

- `validacao-terminologica`:
  - o comando único passa a ter duas etapas, com trava;
  - a listagem passa a trazer as pendências de idiomas;
  - novos requisitos: completude de idiomas, conferência efêmera da versão (`--versao`),
    "Termo livre" sem recomendação e autoteste da trava e da versão.
- `leitura-do-protocolo`:
  - a célula vazia admitida passa a conviver com o marcador "sem equivalente";
  - a conferência estrutural entre idiomas conta o marcador à parte;
  - novo requisito: a forma do marcador e as recusas.

## Impact

- **Código.**
  - Em `src/rsl/termos/`: `validacao.py` (etapas, trava, `--versao`), `consulta.py`
    (reuso da consulta para o candidato) e `registro.py` (o marcador fora de
    `termos_do_quadro`).
  - Também `src/rsl/leitura.py` (marcador), `src/rsl/gramatica.py` (literal do marcador),
    `src/rsl/__main__.py` (opção `--versao`) e os autotestes de validação e de leitura.
- **Documentos.**
  - A skill `estabelecer-controle-terminologico` ganha a seção de versão e a ordem nova.
  - `docs/procedimentos.md` recebe o passo e o bloco regenerado, e o `README.md` também
    entra, se citar as fases.
  - `data/historico.md` recebe a decisão de método, pela skill `registrar-decisao`.
- **Fonte externa.** O `--versao` faz requisições sob demanda, uma por vez, com pausa. A
  trava reduz as requisições do `--gravar` enquanto o quadro está incompleto.
- **Transição.** Com o quadro atual, o `--gravar` passa a parar na etapa 1 pelas seis
  células vazias de "Termos sinônimos ou relacionados", até o ReT incluir a versão ou pôr o
  marcador.
