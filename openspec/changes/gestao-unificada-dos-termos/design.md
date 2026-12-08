# Design

## Contexto

Situação atual, verificada no código e nos dados:

- **Registro da validação.** `data/validacao_terminologica.toml` tem 217 tabelas. Script e
  pesquisador gravam no mesmo arquivo. `termos/registro.py` lê, converte o layout anterior e
  sincroniza com o quadro.
- **Exceções de flexão.** `data/flexoes.toml` tem 75 exceções por termo e idioma (64
  `nao_contavel`, 11 `irregular`), lidas por `flexao.le_excecoes`, sem faceta. Cerca de 50
  são locuções "educação X".
- **Listas da base.** `estrategia.toml` traz listas de termos copiados (`[[reducao]]`,
  `[[radical]]`, `[[subconjuntos]]`, forma curada). A forma radical da ERIC mistura termos do
  quadro com formas só da base (`learner`, `learners`).
- **Defeito observado.** A regra flexiona a locução sem saber da palavra principal, e daí
  saiu `pedagogical content knowledges` nos procedimentos da scopus e da wos.

## Objetivos

- Um autor por arquivo: o pesquisador no arquivo de termos, o script no registro de consultas.
- Órfã e lista defasada impedidas pela construção, sem depender de conferência posterior.
- Contagem pela palavra principal, com exceção pontual por termo.

Fora dos objetivos: o quadro continua sendo a fonte; não entram raiz pura, grafias, família
de derivação, TG/TE/TR, gênero, conjugação nem biblioteca de flexão.

## Decisões

1. **Leitura combinada por chave.** O leitor junta, por `(faceta, idioma, termo)`, a tabela
   do registro de consultas e a do arquivo de termos numa visão única em memória. Os
   chamadores atuais (`decisao`, `validacao`, `coerencia`) continuam lendo os mesmos campos;
   muda só a origem. Isso limita o alcance da mudança.
2. **Escrita textual.** A sincronização do arquivo de termos e das listas da `estrategia.toml`
   reescreve só os blocos afetados no texto original, sem reserializar o TOML. Assim se
   preservam comentários, ordem e formatação. Cada arquivo é relido e conferido antes da
   troca.
3. **Gravação dos dois arquivos.** Os dois temporários são preparados, um cópia de segurança
   do primeiro é guardada, e os dois são trocados em sequência; se a segunda troca falhar, o
   primeiro é restaurado. A gravação de dois arquivos não é atômica no sistema de arquivos;
   esse procedimento a torna tudo ou nada do ponto de vista do leitor.
4. **Palavra principal.** Em `en`, é a última palavra; numa palavra com hífen, o último
   segmento, como `_plural_en` já faz. Em `pt` e `es`, é a primeira palavra. As palavras
   seguintes antes da preposição continuam concordando pela regra atual (`práticas
   pedagógicas`). Precedência: termo, depois palavra, depois regra. A recusa por terminação
   indecidível vale só quando nada é declarado.
5. **Migração como subcomando único.** `termos migrar` reaproveita a conversão de layout que o
   leitor já tem e lê os caminhos de origem por argumento, para rodar com a configuração de
   transição. Ela não condensa exceções em palavras: só lista as candidatas, por decisão do
   pesquisador.
6. **Forma da base no adaptador.** `[[formas_da_base]]` fica no `adaptador.toml`, por decisão do
   pesquisador, como o que a base aceita fora do quadro. A forma é escrita sem flexão, e a
   lista da `estrategia.toml` a cita como cita termo do quadro.

## Riscos e compromissos

- **Duas fontes para o mesmo termo.** O quadro (os termos) e o arquivo de termos (os
  atributos) precisam bater. A sincronização cria e retira tabelas, mas a coerência entre os
  dois é conferida (dessincronia reprova), não impedida.
- **Transição da configuração.** Entre a migração e a retirada das chaves anteriores, só
  `termos migrar` roda. A mensagem de CONFIGURACAO diz o que fazer.
- **Ordem com as changes abertas.** `sincronia-controle-terminologico` (classificação e
  orientação) deve ser aplicada antes: a tabela de orientação dela ganha aqui os tipos novos
  (dessincronia do arquivo de termos, forma solta, seleção defasada). `refatoracao-terminologica`
  renomeia `busca gerar` para `base gerar`; a change aplicada depois ajusta os nomes.
- **Mudança de contagem na migração.** A migração preserva toda exceção. As formas dos
  procedimentos só mudam quando o pesquisador declarar `[[palavras]]`, e aparecem no ensaio
  com a origem.

## Plano de migração

1. Declarar `[dados] termos` e `[dados] consultas` no `config.toml`, mantendo as chaves
   anteriores.
2. Rodar `termos migrar --de-validacao … --de-flexoes …` (ensaio) e, depois, com `--gravar`.
3. Retirar `[dados] validacao` e `[dados] flexoes` e os arquivos anteriores (o git os guarda).
4. Rodar `termos validar --gravar` e `busca gerar` (ensaio); declarar as palavras candidatas;
   rodar `busca gerar --gravar`.
