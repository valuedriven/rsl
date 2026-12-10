## ADDED Requirements

### Requirement: Comandos canônicos por entidade
Os subcomandos canônicos SHALL ser estes, cada um na forma `<componente> <verbo> [opções]`:

- `projeto mostrar`, `projeto avaliar`, `projeto validar`, `projeto gerar` e
  `projeto atualizar`;
- `protocolo validar` e `protocolo gerar`;
- `termos validar`, `termos padronizar`, `termos migrar`, `termos buscar`, `termos sugerir`
  e `termos ensaiar`;
- `expressoes gerar` e `expressoes contar`;
- `sementes sincronizar`;
- `buscas iniciar`, `buscas gerar`, `buscas sondar`, `buscas importar`, `buscas obter`,
  `buscas versionar`, `buscas expurgar` e `buscas validar`;
- `indicadores gerar`, `indicadores medir`, `indicadores diagnosticar` e
  `indicadores simular`;
- `corpus deduplicar`, `corpus complementar`, `corpus derivar`, `corpus filtrar`,
  `corpus contar` e `corpus validar`.

Nenhum subcomando SHALL receber argumento posicional: base, expressão, arquivo, sondagem,
faceta, idioma, termo e componente da cascata são opções nomeadas.

#### Scenario: Ajuda geral
- **WHEN** se executa `python3 -m rsl -h`
- **THEN** a ajuda lista exatamente os componentes desta lista, agrupados por entidade

#### Scenario: Argumento posicional recusado
- **WHEN** se executa `python3 -m rsl buscas iniciar wos`
- **THEN** a saída tem o código USO, nenhuma pasta é criada, e a mensagem indica `--base`

### Requirement: Lista fechada de componentes
O componente de todo subcomando SHALL ser um desta lista: `projeto`, `protocolo`, `termos`,
`expressoes`, `sementes`, `buscas`, `indicadores` e `corpus`.
Componente fora da lista MUST terminar com o código USO, sem executar operação e sem gravar,
sem encaminhar a outro comando e sem alias. Componente novo exige incluí-lo nesta lista.

#### Scenario: Componente fora da lista
- **WHEN** a conferência de construção percorre uma tabela de comandos com o componente
  `recuperacao`
- **THEN** a conferência reprova, nomeando o componente

### Requirement: Atributo como opção
Sem atributo, o verbo SHALL atuar sobre o próprio componente; o atributo, opção sem valor,
SHALL escolher outro objeto dentro dele. Verbo que não atua sobre o próprio componente MUST
receber exatamente um atributo; sem atributo, ou com mais de um em qualquer verbo, MUST
terminar com USO, listando os atributos aceitos. Opção que só muda a apresentação do mesmo
objeto não é atributo. Opção alheia ao atributo escolhido MUST terminar com USO.

#### Scenario: Atributo obrigatório
- **WHEN** se executa `python3 -m rsl indicadores medir`
- **THEN** a saída tem o código USO e lista `--recuperacao`, `--fidelidade` e
  `--sensibilidade`

#### Scenario: Atributos em conflito
- **WHEN** se executa `python3 -m rsl indicadores medir --recuperacao --sensibilidade --base wos`
- **THEN** a saída tem o código USO, e nada é medido nem gravado

#### Scenario: Opção alheia ao atributo
- **WHEN** se executa `python3 -m rsl indicadores medir --recuperacao --termo X`
- **THEN** a saída tem o código USO, porque `--termo` só vale com `--sensibilidade` em
  `indicadores simular`

#### Scenario: Ajuda por atributo
- **WHEN** se executa `python3 -m rsl indicadores medir -h`
- **THEN** a ajuda lista cada atributo com as opções que ele aceita

#### Scenario: Verbo sobre o próprio componente
- **WHEN** se executa `python3 -m rsl projeto mostrar --etapas`
- **THEN** a saída é o estado do projeto na vista de etapas, sem exigir atributo, e
  `projeto mostrar --configuracao --pendencias` sai com USO

### Requirement: Uma regra por opção
Uma opção SHALL ter o mesmo nome, o mesmo placeholder, a mesma aridade e o mesmo significado
em todo subcomando que a aceita. Quando o subcomando submete várias consultas, a opção que se
refere a uma delas SHALL ser repetível e trazer o identificador da consulta antes do valor
(`--retorno CONSULTA RETORNO`, `--retorno NIVEL RETORNO`); com uma consulta só, o valor vem
sozinho (`--retorno RETORNO`). Em particular:

- `--data-hora DATA_HORA` MUST ser obrigatória em todo registro e MUST NOT ter padrão;
- `--lote MANIFESTO` SHALL ler um arquivo TOML com as entradas do registro individual,
  conferir todas antes de gravar e, havendo recusa, MUST NOT gravar nenhuma, listando todas
  e terminando com o código mais grave;
- `--rebaixar` SHALL baixar de novo as cópias de execução que o comando usa; `--force` MUST
  NOT ser aceito.

#### Scenario: Retorno por consulta na sondagem
- **WHEN** se executa `buscas sondar --base wos --sondagem SD3 --retorno 2 15
  --data-hora 2026-12-10T10:00 --gravar`
- **THEN** o retorno 15 é registrado para a consulta 2 da SD3, e as demais consultas ficam
  sem retorno

#### Scenario: Importação sem data e hora
- **WHEN** se executa `buscas importar --base wos --expressao EB4 --arquivo e.ris
  --retorno 98 --sem-filtro --gravar` sem `--data-hora`
- **THEN** a saída tem o código USO, nada é importado no Zotero e o registro das execuções
  não muda

#### Scenario: Opção antiga de nova baixa
- **WHEN** se executa `python3 -m rsl indicadores medir --recuperacao --force`
- **THEN** a saída tem o código USO e a mensagem indica `--rebaixar`

#### Scenario: Prova por construção
- **WHEN** o autoteste declara numa cópia da tabela a mesma opção com dois placeholders
- **THEN** a montagem da tabela reprova, nomeando a opção e os dois comandos

### Requirement: Leitura do instantâneo com --copia
`--copia` SHALL ler o instantâneo da fonte externa que o comando usa, em vez da fonte viva,
sem acesso à rede; a ajuda de cada comando SHALL nomear a chave do `config.toml` do
instantâneo que ele lê. `--instantaneo` MUST NOT ser aceito.

#### Scenario: Contagens sem o Zotero
- **WHEN** se executa `python3 -m rsl corpus contar --copia`
- **THEN** as contagens vêm do registro das execuções e de `[execucao] instantaneo_prisma`,
  e o Zotero não é acessado

#### Scenario: Opção antiga do instantâneo
- **WHEN** se executa `python3 -m rsl corpus contar --instantaneo`
- **THEN** a saída tem o código USO e a mensagem indica `--copia`

### Requirement: Repartição das conferências
Cada conferência de `documentos validar` e de `dados validar` SHALL continuar, sem mudar a
regra que aplica, no comando do componente do arquivo que ela pode reprovar:
`protocolo validar`, `buscas validar`, `corpus validar`, `projeto validar --configuracao` ou
`projeto validar --dependencias`. A conferência das bases SHALL seguir a regra mais
estrita das duas de hoje, a de `documentos validar`. O autoteste SHALL provar que cada
conferência repartida reprova no comando de destino.

#### Scenario: Procedimento gravado defasado
- **WHEN** o procedimento gravado de uma base difere da geração
- **THEN** `buscas validar --base` dessa base reprova, e `protocolo validar` não acusa o
  procedimento

#### Scenario: Arquivo fora das chaves da entidade
- **WHEN** a pasta de uma entidade contém um arquivo que nenhuma chave do `config.toml` nomeia
- **THEN** `projeto validar --configuracao` reprova, nomeando o arquivo

### Requirement: Componentes do protocolo na validação
`protocolo validar` sem atributo SHALL executar todas as conferências do protocolo; com
`--termos`, `--expressoes`, `--criterios`, `--fontes`, `--questoes` ou `--sementes`, SHALL
executar só as do componente. Nenhum desses componentes SHALL ter `validar` próprio, exceto
`termos validar`, que é a validação terminológica.

#### Scenario: Componente do protocolo
- **WHEN** um critério de elegibilidade está sem justificativa
- **THEN** `protocolo validar` e `protocolo validar --criterios` reprovam, e
  `protocolo validar --sementes` não acusa o critério

### Requirement: Escrita só com --gravar
Todo subcomando que grava em arquivo de `[protocolo]`, `[gestao]` ou `[execucao]`, ou no
Zotero, SHALL aceitar `--gravar` e, sem ele, MUST NOT gravar: mostra o que gravaria e termina
com o código de sucesso. Saída regenerável de `[saidas]` e cache de `[temporarios]` não
exigem `--gravar`.

#### Scenario: Registro de sondagem sem --gravar
- **WHEN** se executa `buscas sondar --base wos --sondagem SD3 --retorno 1 40
  --data-hora 2026-12-10T10:00`
- **THEN** a saída mostra o registro que seria gravado, e as sondagens da pasta `wos` não
  mudam

#### Scenario: Importação sem --gravar
- **WHEN** se executa `buscas importar` com todos os dados válidos e sem `--gravar`
- **THEN** a saída mostra a coleção e a entrada que seriam criadas, e o Zotero e o registro
  das execuções não mudam

#### Scenario: Início da base sem --gravar
- **WHEN** se executa `buscas iniciar --base nova` sem `--gravar`
- **THEN** a saída lista os arquivos que seriam criados, e nenhuma pasta é criada

### Requirement: Saída JSON de mostrar e validar
Todo subcomando `mostrar` e `validar` SHALL aceitar `--json` e, com ele, imprimir só um
documento JSON na saída padrão, com o mesmo código de saída da forma textual.

#### Scenario: Validação do protocolo em JSON
- **WHEN** se executa `python3 -m rsl protocolo validar --json`
- **THEN** a saída padrão é um documento JSON válido, e o código de saída é o mesmo de
  `protocolo validar`

### Requirement: Nomes retirados pela organização por entidade
Os componentes `documentos`, `dados`, `gramatica`, `pendencias`, `dependencias`,
`autoteste`, `configuracao`, `versoes`, `strings`, `catalogo`, `cobertura`, `recuperacao`,
`fidelidade`, `sensibilidade`, `base`, `sondagem`, `execucoes`, `registros` e `filtragem`,
e as ações `expressoes derivar`, `execucoes versoes` e `autoteste executar`, MUST terminar com
o código USO, sem executar operação e sem gravar, sem encaminhar ao comando novo e sem alias.
O autoteste SHALL provar a recusa de um comando de cada componente retirado, com contraprova
de que o canônico é aceito, e SHALL falhar quando um componente retirado é reintroduzido numa
cópia da tabela.

#### Scenario: Medição pelo componente antigo
- **WHEN** se executa `python3 -m rsl recuperacao medir`
- **THEN** a saída tem o código USO, nada é medido, e `indicadores medir --recuperacao` é aceito

#### Scenario: Recusa desligada
- **WHEN** o autoteste reintroduz o componente `registros` numa cópia da tabela
- **THEN** o caso de nome retirado falha

### Requirement: Nome de comando gravado em arquivo
Nome de comando que um leitor interpreta num arquivo do projeto SHALL ser conferido contra a
tabela de comandos: aresta de regeneração de `[gestao] avaliacao` com comando que a tabela
não declara MUST reprovar o grafo. Marcador de bloco gravado em arquivo do projeto MUST NOT
conter nome de comando; o marcador de início dos resultados registrados no `sondagens.toml`
é `# >>> resultados registrados — gerado; não editar`, e arquivo com outro marcador MUST
reprovar com DADOS.

#### Scenario: Aresta com comando retirado
- **WHEN** uma aresta de regeneração de `gestao/avaliacao.toml` traz `comando = "base gerar"`
- **THEN** a leitura do grafo reprova, nomeando a aresta e o comando

#### Scenario: Marcador antigo das sondagens
- **WHEN** um `sondagens.toml` traz o marcador que cita `sondagem executar`
- **THEN** `buscas sondar` sai com DADOS, sem ler nem gravar resultados

## MODIFIED Requirements

### Requirement: Convenção de nomes
Os subcomandos SHALL ser `<componente> <ação> [opções]`, com a ação no infinitivo, em
português e sem acento, e o componente um nó da hierarquia revisão → entidade → componente,
da lista fechada de componentes. Não há exceção: todo subcomando tem componente e ação, e
nenhum tem argumento posicional. Os arquivos que os subcomandos gravam SHALL seguir estas
regras:

- `snake_case`, em português e sem acento;
- o nome é o substantivo do conteúdo;
- quando há um arquivo por chave (expressão, base), o sufixo é a chave em minúsculas, e
  com duas chaves, a base antes da expressão (`fidelidade_wos_eb2.csv`,
  `sensibilidade_wos.toml`).

O nome de cada arquivo de entrada e de saída SHALL vir do `config.toml`: o das saídas
regeneráveis, de `[saidas]`; o do juízo do pesquisador sobre os resultados, de `[execucao] sensibilidade`.

#### Scenario: Saída por expressão
- **WHEN** `indicadores medir --fidelidade --base wos --expressao EB2 --arquivo e.ris` confere a
  EB2 na WoS
- **THEN** a saída gravada se chama `fidelidade_wos_eb2.csv`

#### Scenario: Planilha de validação
- **WHEN** a configuração é a do projeto
- **THEN** o arquivo de termos se chama `controle_terminologico.toml` e o registro de
  consultas, `consultas_terminologicas.toml`, e não há arquivo de resultado técnico

#### Scenario: Ação nominal recusada
- **WHEN** se tenta registrar um comando cuja ação é substantivo, como a validação do
  componente `termos`
- **THEN** o nome canônico é `termos validar`, e o substantivo não é aceito como comando

#### Scenario: Arquivo de sensibilidade
- **WHEN** `indicadores medir --sensibilidade --base wos` grava a amostra da WoS
- **THEN** o arquivo se chama `sensibilidade_wos.toml` e o nome vem de `[execucao] sensibilidade`

#### Scenario: Saídas da sensibilidade
- **WHEN** `indicadores medir --sensibilidade --base wos` roda
- **THEN** a visão de leitura se chama `leitura_sensibilidade_wos.md` e a perda
  `perda_wos.csv`, com os nomes de `[saidas] leitura_sensibilidade` e `[saidas] perda`

### Requirement: Lista fechada de ações
A ação de todo subcomando SHALL ser um verbo desta lista, com o significado declarado:

| Verbo | Significado |
| --- | --- |
| `mostrar` | exibe estado, contrato ou roteiro, sem julgar |
| `validar` | confere contra regras e reprova; com `--gravar`, aplica as correções que calcula |
| `avaliar` | aplica a rubrica e produz o dossiê, sem reprovar |
| `medir` | calcula métrica sobre dados reais, com o parâmetro do protocolo |
| `ensaiar` | prévia sobre caso mínimo, limite inferior, sem valor de aceite |
| `diagnosticar` | explica a causa de um resultado medido |
| `simular` | calcula o efeito de alteração hipotética sem aplicá-la |
| `gerar` | produz saída derivada de fonte do projeto |
| `derivar` | calcula conjuntos derivados das execuções, sem nova consulta |
| `contar` | calcula contagens a partir das execuções ou do Zotero, sem nova consulta à base |
| `filtrar` | prepara a filtragem dos estudos a partir dos registros derivados |
| `iniciar` | cria estrutura a partir do modelo, sem sobrescrever; com `--gravar`, cria |
| `sondar` | roteiro e registro de sondagem |
| `importar` | traz exportação externa e registra a execução |
| `obter` | recompõe cache a partir da fonte viva |
| `versionar` | calcula a versão ativa por par e lista as execuções; com `--gravar`, materializa o estado |
| `expurgar` | planeja e, com `--gravar`, apaga itens e coleções das versões vencidas |
| `sincronizar` | alinha fonte externa ao arquivo do projeto e refaz a cópia |
| `buscar` | consulta fonte externa e grava o registro |
| `sugerir` | propõe candidatos |
| `padronizar` | aplica ao quadro as propostas de padronização com resposta única; sem `--gravar`, mostra o plano |
| `migrar` | converte arquivos da forma anterior para a vigente; sem `--gravar`, mostra o plano |
| `deduplicar` | planeja e, com `--gravar`, executa a deduplicação |
| `complementar` | preenche campo vazio de registro a partir de fonte externa; sem `--gravar`, mostra o plano |
| `atualizar` | executa em ordem a regeneração do defasado |

Verbo novo exige incluí-lo nesta lista e na tabela de comandos. `conferir`, `executar` e
`versoes` não estão na lista; `registrar` não entra.

#### Scenario: Ação fora da lista reprovada
- **WHEN** a conferência de construção percorre uma tabela de comandos com a ação `conferir`
- **THEN** a conferência reprova, porque `conferir` não está na lista fechada

### Requirement: Garantia por construção
Uma conferência SHALL percorrer a tabela de comandos e reprovar componente sem ação,
componente fora da lista fechada de componentes, ação fora da lista fechada de ações,
placeholder fora da lista fechada de placeholders, opção que recebe valor sem placeholder
declarado, verbo com mais de um atributo sem exclusividade e subcomando que grava sem
`--gravar`. Opção oculta da ajuda não é conferida. O autoteste SHALL injetar um verbo e um
placeholder fora das listas e exigir a reprovação; com a conferência desligada, o caso SHALL
falhar.

#### Scenario: Componente sem ação
- **WHEN** a conferência de construção encontra um componente sem ação
- **THEN** reprova, nomeando o componente

#### Scenario: Placeholder fora da lista
- **WHEN** a conferência de construção encontra um metavar fora da lista fechada
- **THEN** reprova, nomeando o placeholder

#### Scenario: Conferência desligada
- **WHEN** o autoteste desliga a conferência e injeta um verbo fora da lista
- **THEN** o caso de garantia por construção falha

#### Scenario: Opção sem placeholder
- **WHEN** a conferência de construção encontra uma opção que recebe valor e exibe o nome
  gerado do destino, como `--data-hora DATA_HORA` sem placeholder declarado
- **THEN** reprova, nomeando o comando e a opção
