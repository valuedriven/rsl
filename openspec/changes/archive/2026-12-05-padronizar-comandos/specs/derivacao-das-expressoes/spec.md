# Spec Delta

## MODIFIED Requirements

### Requirement: Uma ação por saída da derivação
A derivação SHALL ter três ações, cada uma gravando só a sua saída em `[saidas]`:
`expressoes derivar` grava as contagens (`contagens_busca.csv`), `registros derivar` grava os
registros (`registros.csv`) e `triagem derivar` grava a ordem de triagem
(`ordem_triagem.csv`). O conteúdo de cada arquivo MUST ser idêntico ao que
`expressoes derivar` gravava antes da mudança, sobre as mesmas exportações, e a saída de cada
ação MUST nomear o arquivo gravado.

#### Scenario: Contagens
- **WHEN** se executa `expressoes derivar`
- **THEN** só `contagens_busca.csv` é gravado, e `registros.csv` e `ordem_triagem.csv` não
  são tocados

#### Scenario: Registros
- **WHEN** se executa `registros derivar`
- **THEN** só `registros.csv` é gravado, com a marca `duplicata_de` da primeira passagem

#### Scenario: Ordem de triagem
- **WHEN** se executa `triagem derivar`
- **THEN** só `ordem_triagem.csv` é gravado

#### Scenario: Conteúdo preservado
- **WHEN** as três ações rodam sobre as mesmas exportações sintéticas que o comando único
  anterior
- **THEN** cada arquivo é idêntico byte a byte ao correspondente anterior

#### Scenario: Autoteste das três ações
- **WHEN** o autoteste roda cada ação sobre exportações sintéticas
- **THEN** cada uma grava só o seu arquivo, e o conteúdo coincide com o esperado; se uma
  ação gravar arquivo de outra, o caso falha

### Requirement: Arquivos de entrada e de saída lidos da configuração
A derivação, a recuperação das sementes, a fidelidade, a sensibilidade e o instrumento de recuperação das sementes
SHALL obter do `config.toml` o caminho de cada arquivo que leem ou gravam. Isso inclui
o registro das execuções (`[dados] registro`), o cache das exportações
(`[dados] execucoes`), o arquivo de sementes (`[documentos] sementes`), a cópia da
coleção do Zotero (`[dados] zotero`), as saídas regeneráveis na pasta de `[saidas]`, dentro
de `[dados] temporarios`, e o arquivo de sensibilidade de `[analise]`.

#### Scenario: Registro em outro caminho
- **WHEN** o `config.toml` aponta o registro das execuções para outro caminho
- **THEN** `execucoes importar`, `execucoes obter`, `registros deduplicar`, `expressoes derivar`,
  `registros derivar`, `triagem derivar` e `dados validar` leem e gravam esse caminho, e as
  mensagens o nomeiam

#### Scenario: Cache em outro caminho
- **WHEN** `[dados] execucoes` aponta outra pasta
- **THEN** `execucoes importar` e `execucoes obter` gravam nela, e as análises a leem

#### Scenario: Arquivo de sementes em outro caminho
- **WHEN** `[documentos] sementes` aponta outro arquivo
- **THEN** `cobertura ensaiar` e `recuperacao medir` leem as sementes desse arquivo

#### Scenario: Chave antiga do arquivo de conferência
- **WHEN** o `config.toml` traz a chave `[dados] sementes`
- **THEN** a configuração reprova, nomeando a chave, como as demais chaves fora do esquema

#### Scenario: Cópia da coleção em outro caminho
- **WHEN** `[dados] zotero` aponta outro arquivo
- **THEN** `cobertura ensaiar`, `recuperacao medir` e `sementes sincronizar --gravar` leem e
  gravam esse arquivo

#### Scenario: Saídas da derivação fora de data/
- **WHEN** `expressoes derivar`, `registros derivar` e `triagem derivar` rodam com a
  configuração do projeto
- **THEN** `contagens_busca.csv`, `registros.csv` e `ordem_triagem.csv` são gravados em
  `tmp/`, e nenhum deles se grava em `data/`

### Requirement: Retorno declarado obrigatório no registro de execução
`execucoes importar` SHALL exigir `--retorno` na validação de argumentos. Sem ele, o
subcomando MUST sair com USO antes de ler qualquer arquivo, e nada é registrado. A ajuda
(`-h`) SHALL apresentar `--retorno` como obrigatório.

#### Scenario: Sem retorno
- **WHEN** `execucoes importar wos EB4 exportacao.txt` é executado sem `--retorno`
- **THEN** o subcomando sai com USO, nomeia `--retorno` como argumento exigido, e o
  registro das execuções não muda

#### Scenario: Ajuda
- **WHEN** `execucoes importar -h` é executado
- **THEN** a sinopse mostra `--retorno RETORNO` fora de colchetes

#### Scenario: Retorno no arquivo novo
- **WHEN** `execucoes importar` conclui uma execução com `--retorno 49`
- **THEN** a entrada em `data/consulta_bases.json` traz `retorno` igual a 49

### Requirement: Registro de execução ausente remete à primeira execução registrada
Quando `[dados] registro` não existe, `pendencias mostrar` SHALL relatar a ausência e orientar o
registro da primeira execução com `execucoes importar`. A orientação MUST NOT mandar
reconstituir o registro a partir dos procedimentos de busca ou da memória.

#### Scenario: Registro ausente
- **WHEN** `pendencias mostrar` é executado sem `data/consulta_bases.json`
- **THEN** a linha da ausência nomeia `execucoes importar` e não contém "reconstitua"

### Requirement: Corpus da derivação é a executada
`expressoes derivar`, o conjunto derivado de `fidelidade medir` e `recuperacao medir` SHALL
ler só as execuções registradas da expressão executada. As execuções da sonda e das
expressões de conferência MUST NOT entrar nos registros, nas contagens, na ordem de
triagem nem na recuperação das sementes. `sensibilidade medir` SHALL continuar lendo a executada e
a sonda.

#### Scenario: Registro só da sonda
- **WHEN** a base tem EB4 e EB5 registradas, e um registro está só na exportação da EB5
- **THEN** esse registro não aparece em `registros.csv` nem em `ordem_triagem.csv`, e a
  contagem da executada em `contagens_busca.csv` é igual ao número de registros únicos da
  EB4

#### Scenario: Semente só na sonda
- **WHEN** uma semente aparece só na exportação da EB5
- **THEN** `recuperacao medir` não a conta como recuperada

#### Scenario: Execução direta da expressão de conferência
- **WHEN** a EB2 está registrada com exportação própria
- **THEN** `expressoes derivar` não lê essa exportação, e as contagens brutas não a somam;
  `fidelidade medir <base> EB2 <arquivo>` lê o arquivo como execução direta e compara
  com o conjunto derivado da EB4 da mesma base

#### Scenario: Sensibilidade inalterada
- **WHEN** a base tem EB4 e EB5 registradas
- **THEN** `sensibilidade medir` mede a perda da EB5 para a EB4 como antes

### Requirement: Relato das execuções lidas
`expressoes derivar`, `fidelidade medir` e `recuperacao medir` SHALL relatar, antes do
resultado, as execuções lidas e as registradas que deixaram de fora, cada uma com a
expressão e o motivo.

#### Scenario: Execuções deixadas de fora
- **WHEN** a base tem EB2, EB3, EB4 e EB5 registradas e se executa `expressoes derivar`
- **THEN** o relato lista a EB4 como lida, e a EB2, a EB3 e a EB5 como deixadas de fora,
  a EB5 como sonda e as outras como execução direta de conferência

### Requirement: Fidelidade por base
`fidelidade medir` SHALL receber a base e SHALL derivar o conjunto só das exportações
da executada dessa base, com o vocabulário dela. A execução direta SHALL ser o arquivo
dado ou, sem ele, as exportações registradas da expressão na base. Base sem a executada
registrada, ou sem execução direta registrada quando não se dá arquivo, MUST sair com
DADOS e nomear o registro que falta. A executada e a sonda MUST ser recusadas com USO.

#### Scenario: Corpus de outra base
- **WHEN** a WoS e a Scopus têm a EB4 registrada, e um registro só da EB4 da Scopus
  satisfaz a EB2
- **THEN** `fidelidade medir wos EB2` não o conta no conjunto derivado

#### Scenario: Execução direta registrada
- **WHEN** a EB2 da WoS está registrada e se executa `fidelidade medir wos EB2`
- **THEN** a execução direta são as exportações registradas da EB2 na WoS

#### Scenario: Sem execução direta
- **WHEN** a base não tem a EB2 registrada e não se dá arquivo
- **THEN** o subcomando sai com DADOS e mostra o `execucoes importar` que falta

### Requirement: Fidelidade recusa execução defasada
`fidelidade medir` MUST recusar com REPROVADO, antes de gravar as divergências, quando
alguma execução lida está defasada: as da executada que formam o conjunto derivado e, sem
ARQUIVO, as da execução direta. Defasada é a execução com texto registrado diferente do
texto vigente da expressão na fonte da base, ou sem texto registrado. A recusa SHALL nomear
base, expressão, execução e motivo.

#### Scenario: Executada defasada
- **WHEN** a EB4 da WoS está registrada com o texto de antes da mudança das STRs e se
  executa `fidelidade medir wos EB2`
- **THEN** o comando sai com REPROVADO, nomeia a EB4 da WoS e o motivo, e não imprime a
  divergência nem grava `tmp/fidelidade_wos_eb2.csv`

#### Scenario: Execução direta defasada
- **WHEN** a EB4 da WoS está vigente, a EB2 registrada não, e não se dá arquivo
- **THEN** o comando sai com REPROVADO, nomeando a EB2 da WoS

#### Scenario: Arquivo explícito
- **WHEN** se dá ARQUIVO e a EB4 da base está vigente
- **THEN** o arquivo é lido como execução direta sem conferência de texto, e a fidelidade é
  medida como antes da mudança

#### Scenario: Arquivo explícito com a executada defasada
- **WHEN** se dá ARQUIVO e a EB4 da base está defasada
- **THEN** o comando sai com REPROVADO, nomeando a EB4

### Requirement: Autoteste prova a recusa da defasagem na fidelidade
O autoteste SHALL provar, com exportações sintéticas, que `fidelidade medir` recusa a
executada defasada e a execução direta defasada sem gravar, e aceita as vigentes; cada caso
MUST falhar com a guarda desligada.

#### Scenario: Guarda desligada
- **WHEN** a guarda da defasagem é desligada
- **THEN** o caso da executada com texto diferente do vigente falha, porque o comando grava o
  arquivo de divergências

### Requirement: Recorte local na leitura das exportações
Na base que declara o recorte temporal com `destino = "local"`, toda leitura das exportações
registradas da base SHALL retirar os registros com ano fora do intervalo do protocolo antes do
uso, em `expressoes derivar`, `recuperacao medir`, `recuperacao diagnosticar`,
`fidelidade medir`, `sensibilidade medir`, `sensibilidade diagnosticar`,
`sensibilidade simular` e `indicadores gerar`.
Registro sem ano legível MUST ser mantido e marcado, como na regra geral. Nas demais bases, a
leitura não muda.

#### Scenario: Perda da sonda sem registros antigos
- **WHEN** a EB5 da ERIC exportada sem filtro de data traz registros de 2005 que a EB4 não
  traz
- **THEN** `sensibilidade medir eric` não os conta na perda nem os põe na amostra

#### Scenario: Aderência com recorte local
- **WHEN** uma semente esperada na ERIC está na exportação da EB4 com ano 2019
- **THEN** `recuperacao medir` a conta como recuperada, e registro de 2010 da mesma exportação
  não entra no corpus da derivação

#### Scenario: Ano ilegível
- **WHEN** um registro da exportação da ERIC não tem ano legível
- **THEN** ele é mantido e marcado `ano ausente`, como nas demais bases

#### Scenario: Base com filtro na busca
- **WHEN** a WoS declara CE1 com `destino = "consulta"`
- **THEN** a leitura das exportações da WoS não retira registro, e registro fora do intervalo
  segue relatado pela conferência do recorte

### Requirement: Recorte local relatado à parte da conferência
`expressoes derivar` SHALL relatar, por base, os registros retirados pelo recorte local, separados
da linha de conferência do recorte, que nas bases com filtro na busca continua esperando zero
e pedindo investigação quando não é zero.

#### Scenario: ERIC com recorte local e WoS com filtro
- **WHEN** a exportação da ERIC traz registros anteriores a 2017 e a da WoS não
- **THEN** o relato da derivação mostra os retirados da ERIC como recorte local, e a linha de
  conferência do recorte mostra zero, sem pedido de investigação

#### Scenario: Divergência numa base com filtro
- **WHEN** a exportação da WoS traz um registro de 2015
- **THEN** a linha de conferência do recorte o mostra e pede investigação, como antes
