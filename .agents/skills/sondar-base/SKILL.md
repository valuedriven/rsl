---
name: sondar-base
description: "Sonda a sintaxe de uma base (passos 2 e 3): roteiro, execução por `buscas sondar`, leitura e registro do resultado e situação de cada elemento. Use ao apurar ou registrar sintaxe de base."
---

# Sondar a sintaxe de cada base

Esta skill cobre os passos 2 e 3 do fluxo de busca: a sondagem manual e o informe do
resultado. O ajuste dos parâmetros que se segue (passo 4) e a geração (passo 5) são de
`adaptar-base`; a execução da busca com as expressões adaptadas e a importação dos
resultados (passos 6 e 7) são de `executar-busca`.

Uma sondagem responde a **uma** pergunta sobre o comportamento de uma base: "o prefixo de
campo restringe?", "as aspas exigem a sequência?", "o curinga trunca?". Ela existe porque a
documentação de uma base e o seu comportamento divergem com frequência, e uma estratégia de
busca montada sobre comportamento suposto falha em silêncio.

A sondagem é **desenhada antes** de ser executada: objetivo, consultas, o que observar e o
que cada resultado significa ficam escritos no roteiro do procedimento de busca da base. Só
então se executa. Sondagem desenhada depois do resultado justifica o resultado, não o testa.

## 1. O que apurar em cada base

Cada elemento de sintaxe fica no `adaptador.toml` da pasta da base, com categoria e, conforme
o caso, a sondagem que o verifica ou a situação declarada; o roteiro das sondagens fica no
`sondagens.toml`. O esquema, as categorias mínimas e o que reprova estão em `python3 -m rsl
projeto mostrar --gramatica`. Elementos a apurar, todos — o que a base não tiver se registra como inexistente,
com a fonte da ausência:

- **campos**: rótulo ou *tag*, o que cada um cobre (título, resumo, palavras-chave de autor,
  palavras-chave atribuídas, descritor controlado), e se a restrição de campo funciona de
  fato;
- **operadores**: booleanos, precedência, caixa, operador implícito entre palavras;
- **frase**: aspas, e o que acontece com hífen, barra e parêntese dentro delas; se as aspas
  desligam a lematização e o localizador interno de sinônimos, ou formam locução aproximada,
  que já inclui plurais e admite truncamento, e se há uma segunda forma de locução, exata;
- **truncamento e curinga**: símbolo, mínimo de caracteres antes do curinga, se o curinga
  desliga a lematização (o radical truncado recupera as flexões, mas não a variante
  ortográfica: `color*` não alcança `colour`), se a derivação de radicais está desativada
  (correspondência exata mesmo sem aspas), e se o curinga é aceito dentro de locução entre
  aspas;
- **lematização**: plural regular, irregular, idiomas em que é documentada — e, até ser
  **medida** por sondagem registrada (`adaptar-base`, seção "Flexão de número por base"), o elemento fica não
  verificado e a fonte declara o plural explícito;
- **diacríticos**: não presumir que `ontolog*` recupere `ontología`, nem que `prática` e
  `pratica` sejam equivalentes; testar com semente conhecida em cada língua;
- **proximidade**: operador, distância padrão, se aceita grupos de cada lado;
- **agrupamento**: parênteses, mistura de campos num grupo, grupo isolado;
- **limites**: teto de caracteres da consulta — que alimenta o teto da cobertura da base —,
  de operadores booleanos (que pode variar com o campo pesquisado), de conjuntos por sessão, de
  **retorno exibido** e de **exportação**;
- **filtros**: ano, idioma, tipo documental, revisão por pares, texto completo — e para cada
  um **se vai na consulta ou só na interface**, e se convive com o resto da sintaxe;
- **vocabulário controlado** próprio da base e o campo em que opera;
- **idioma de indexação** dos registros;
- **exportação**: formatos, campos incluídos, tamanho do lote.

**Documentação não é comportamento.** Bases já contradisseram a própria documentação —
curinga que devolve zero, operador que zera o retorno quando há grupo, teto de retorno não
anunciado. O que a expressão usa e só a documentação sustenta fica marcado como a medir, e a
sondagem é obrigatória antes da primeira execução numa base. Em base regional ou de nicho, de
capacidade booleana em geral não documentada, sondam-se ao menos parênteses aninhados, aspas,
truncamento e comprimento máximo da consulta.

## 2. Onde pesquisar

Na documentação pública do provedor, que se lê sem autenticação. Ler página pública de ajuda
é consulta, não automação de interface — uma página por vez, **sem nova tentativa após
erro**, e isso se diz expressamente a quem for delegada a leitura. Executar consulta na base
segue as regras de acesso do `AGENTS.md` §9 (§7 desta skill). Página que não abriu
é pendência registrada, nunca "a base não tem".

## 3. Situação de cada elemento

A situação diz **como** o elemento foi apurado: pela documentação oficial, por material de
terceiro, por medição registrada, ainda não verificado, ou inexistente. Cada situação exige
a sua evidência, e a gramática diz qual. Duas regras de método valem acima da forma:

- medição só existe por resultado registrado **da própria base**: o elemento que aponta
  `sondagem` tem a situação e a citação **calculadas** do resultado (sem resultado,
  `nao_verificado`), e não as declara; `medicao` declarada reprova. A citação em prosa sem
  lastro reprova na conferência dos dados, só naquela base;
- inexistente exige a fonte da ausência: não localizar não é não existir.

## 4. O roteiro

Todo elemento não verificado que se possa testar ganha uma sondagem no roteiro da fonte,
desenhada como nas seções 5 e 6. Regra de montagem que a composição pressupõe é apurada do
mesmo modo, com a mesma exigência de situação.

Cada consulta do roteiro sai pronta para colar. Quando a sondagem mede a própria consulta da
busca (o comprimento máximo, a proximidade entre grupos), o roteiro aponta a expressão em
vez de copiar o texto, e o gerador escreve o texto igual ao da seção 4: copiado à mão, ele
divergiria na alteração seguinte do quadro terminológico. Consulta descrita em prosa ("o
bloco da geral") não é consulta: quem a executa teria de montá-la à mão, e a fonte reprova.

O roteiro de uma sondagem sai impresso, pronto para a sessão do pesquisador, por
`python3 -m rsl buscas sondar <sigla> SNDn`, sem `--retorno`: nada se grava. O roteiro se
executa antes da primeira execução numa base, na ordem das dependências. Afirmação
feita de memória — que a ERIC não trunca (`ontolog*` devolve 0), que a BRAPCI tem teto de 1.000
registros no retorno — só vale depois de sondagem registrada no roteiro da própria base, e não
se transfere entre bases.

## 5. Desenho

**Uma variável por vez.** Entre o controle e o teste muda uma coisa só: o prefixo, as aspas,
o curinga, o operador. Se mudam duas, a diferença de retorno não diz qual das duas a causou.
Quando a pergunta envolve várias formas (o curinga depois de oito, três e duas letras), cada
forma é um teste contra o mesmo controle.

**Par teste e controle.** O controle é uma consulta cujo comportamento já se conhece ou se
aceita: termo comum, sem o elemento sob teste, com retorno não nulo. O teste é o controle
com a variável alterada. Sem controle não há comparação: um retorno isolado não diz se o
elemento funcionou.

**Recall de uma transformação.** Para medir quantas sementes esperadas na base cada forma
recupera, o controle é a consulta só com as sementes (`sementes = true`, sem `expressao`) e
cada forma transformada é um teste contra ele, restrito às mesmas sementes (`expressao` com
`sementes = true`).

**Tamanho mínimo que expõe o comportamento.** O termo do controle tem retorno grande o
bastante para que a diferença apareça (dezenas, não unidades) e pequeno o bastante para que
os registros possam ser abertos e conferidos. Termo raro demais dá zero nos dois lados e não
distingue nada; termo amplo demais pode bater no teto de retorno da base.

**Conferência nos registros.** O número não basta quando a hipótese é sobre o conteúdo: para
"o prefixo restringe ao título", abrir alguns registros do teste e ver o termo no título;
para "as aspas exigem a sequência", abrir registros que estão só no controle e ver as
palavras separadas. O roteiro diz quantos registros abrir e o que procurar neles.

**Dependência.** Uma sondagem que usa parênteses depende da que verificou os parênteses;
uma que usa o prefixo de campo depende da que verificou o prefixo. A dependência é
declarada, e o roteiro se executa na ordem dela. Se a sondagem de que outra depende não
confirmou o elemento, a dependente não se executa: o resultado dela seria ilegível.

## 6. Leituras

Antes de executar, escrevem-se as **leituras**: cada resultado observável possível, a
conclusão que ele sustenta e a situação que o elemento passa a ter. Toda sondagem tem ao
menos duas leituras, e uma delas é a **inconclusiva**, que deixa o elemento não verificado.

**Leitura distinguível.** Cada leitura se decide pelo que se observa, sem interpretação:
"teste = 0 sem mensagem", "0 < teste < controle e os registros abertos têm o termo no
título". Leitura que exige juízo ("o retorno parece razoável") não é leitura.

**Zero sem erro é ambíguo.** Retorno zero sem mensagem pode significar que o elemento não
existe, que a sintaxe foi recusada em silêncio, que o termo não ocorre ou que a sessão
falhou. Por isso zero sem erro só confirma uma hipótese quando o controle, na mesma sessão,
tem retorno não nulo e a sondagem foi desenhada para que o zero só possa ter uma causa;
caso contrário, é leitura inconclusiva.

**Resultado que contradiz a estratégia.** Quando o resultado contradiz uma regra em que a
composição da busca se apoia, a situação calculada muda com o registro, e a capacidade que o
elemento sustenta pode perder o lastro e bloquear a base; a correção da estratégia leva ao
pesquisador, porque é decisão de método, não de registro. O juízo de qual leitura se
observou é o de `--leitura`, e o estado de cada leitura é o do roteiro.

**Leitura como relação entre retornos.** A parte da leitura que o retorno decide se
declara em `relacao`, conjunção de comparações entre os retornos (`RETn`, com n a ordem da
consulta) e inteiros: "0 < teste < controle" vira `relacao = "0 < RETn < RETm"`, com n a
posição da consulta do teste e m a da consulta de controle. O que o retorno
não decide (o termo aparece nos registros abertos) vai em `conferir`, verificação qualitativa
que o pesquisador confirma. Com `relacao` em toda leitura não inconclusiva, a leitura é
**calculada** dos retornos, e não escolhida: as relações têm de ser mutuamente exclusivas, e
a ambiguidade (duas relações verdadeiras com os mesmos retornos) é defeito do roteiro, que
reprova em vez de escolher. A inconclusiva não declara `relacao`: é o que resta quando nenhuma
se verifica ou quando a interface exibiu mensagem. A conferência qualitativa só rebaixa a
leitura calculada à inconclusiva, com a observação do que falhou; nunca a promove contra os
retornos. O que não cabe em comparação (aritmética, disjunção) fica como leitura declarada.
Converter a prosa de `resultado` em `relacao` é edição da fonte: confere-se contra o texto e
contra os retornos já registrados antes de gravar.

**Medido não quer dizer que funciona.** A situação "verificado por medição" diz como o
elemento foi verificado, não que ele funciona. "O curinga não trunca no título" é resultado
medido. A conclusão da leitura diz o que se mediu.

## 7. Evidência

**O resultado registrado é a evidência da sondagem.** Registram-se as consultas, o retorno
de cada uma, a mensagem que a interface exibiu (`--mensagem CONSULTA TEXTO`, como "No results
matched your query."), a data e a hora, a leitura observada e a observação; nenhum arquivo
de transcrição, captura ou nota de leitura acompanha o registro, e nada disso se grava em
pasta versionada. Quando a sondagem é de exportação, o arquivo exportado fica em `tmp/`
(`[temporarios] pasta`), fora do controle de versão, e vai em `--exportacao`: o comando
calcula e grava o SHA-256 e as contagens do arquivo (registros, com título, com resumo, com
palavras-chave, com DOI), e a conferência dos dados compara o hash enquanto o arquivo
existir. O que o roteiro pede para observar é o que o registro tem de conter.

Registram-se também a data e a hora em que a sondagem foi feita, não as do registro, e o
texto efetivamente submetido, quando difere do roteiro (a interface que reescreve a
consulta, um termo trocado por necessidade). O texto do roteiro já é o registrado por
padrão: na consulta por referência, o literal resolvido no momento do registro, nunca a
referência, porque a expressão pode mudar depois. O retorno se anota como veio, sem
arredondar.

A sondagem se registra pelo mesmo comando, `buscas sondar --base <sigla> --sondagem SNDn`, agora com `--retorno`
(sinopse em `[guia] fluxo`), com a data e a hora, o retorno de cada consulta, a mensagem da interface, a leitura observada e,
quando houver, a exportação. A leitura calculada dispensa `--leitura`; a que declara
`conferir` exige `--conferido`, dado só depois de feita a verificação qualitativa.

**Sessão com folha.** Para uma sessão com várias sondagens, `buscas sondar --base <sigla> --folha`
grava, antes da sessão, a folha de sessão (`[saidas] folha_sondagens`, em `tmp/`) com as
sondagens pendentes na ordem da §7, o texto de cada consulta e o `conferir` de cada leitura.
Durante a sessão, anota-se na folha o que se observou, como se observou: retorno, mensagem,
data e hora, texto efetivamente submetido. Ao fim da sessão, `buscas sondar --base <sigla> --lote
<folha>` registra tudo de uma vez, pelas mesmas regras do registro individual: uma sondagem
recusada impede todas, e nada se grava até a folha estar coerente. A folha é entrada em
preparo, não registro: registra-se ao fim da mesma sessão, porque `tmp/` não guarda nada, e a
folha preenchida não se sobrescreve sem `--substituir`.

A sondagem se executa na sessão do pesquisador, com o acesso dele, uma consulta por vez,
sem nova tentativa automática. Captcha, aviso de atividade atípica ou bloqueio interrompem
a sondagem, e a interrupção se registra.

## 8. Do resultado à situação

O resultado se grava, com selo, no bloco de resultados do `sondagens.toml` da base; o
roteiro fica intacto, e o bloco não se edita à mão (o selo divergente reprova). Registrado o
resultado, o elemento **já está** na situação da leitura observada, com a citação do
resultado: a situação, a citação e o estado das capacidades que o elemento sustenta são
calculados na leitura da fonte, e o comando os exibe. Não há mudança a levar à fonte; basta
regenerar o procedimento (`buscas gerar --base <sigla> --gravar`, em `adaptar-base`). Elemento que continua não verificado mantém a sondagem no roteiro,
ou passa a declarar `situacao = "nao_verificado"` com o motivo de não a ter.

Sondagem refeita substitui o resultado anterior, e a citação calculada acompanha o resultado
vigente; a citação escrita na prosa tem de ser atualizada à mão, e a conferência dos dados
reprova a que não resolve. O procedimento gerado traz, na §7, o roteiro completo só das
sondagens sem resultado registrado que não bloqueiam a base; a que sustenta capacidade usada
sem lastro não entra, porque a geração reprova, e o roteiro dela sai por `buscas sondar
<sigla> SNDn` ou pela folha de sessão. A registrada vai à tabela "Sondagens registradas", com
a leitura, a conclusão e a citação. Para refazê-la, `python3 -m rsl buscas sondar <sigla> SNDn`, sem `--retorno`, imprime
o roteiro completo, com o resultado vigente, sem gravar. Opção de registro passada sem
`--retorno` sai com USO: o registro incompleto não vira impressão silenciosa.

Elemento sem sondagem precisa de motivo escrito: verificação documental, recurso que
nenhuma consulta usa, recurso que não se localiza na interface. Não localizar não é não
existir: falha de acesso deixa o elemento não verificado, nunca inexistente.

## 9. O que uma sondagem não autoriza

- **Generalizar de um termo para todos.** O curinga que trunca `ontolog*` pode não truncar
  um termo curto; a lematização que casa `ontology` e `ontologies` pode não casar plural
  irregular. A conclusão vale para a forma testada, e a extensão a outras é hipótese.
- **Generalizar de um campo para outro, ou de um idioma para outro.** Lematização medida em
  inglês não diz nada do português.
- **Transferir resultado entre bases**, nem entre interfaces da mesma base (busca simples,
  avançada, API).
- **Valer para sempre.** Bases mudam de comportamento; a sondagem tem data, e a mudança das
  expressões de busca exige repetir as sondagens pertinentes.
- **Reconstruir sondagem antiga.** Resultado não anotado quando a sondagem foi feita não se
  reconstrói de memória nem de prosa: a sondagem se refaz.

## 10. Revisão de um roteiro

Ao revisar o roteiro de uma base, conferir, sondagem a sondagem:

- a pergunta é uma só e o objetivo a diz;
- controle e teste diferem por uma variável, e o controle tem retorno não nulo esperado;
- as leituras cobrem os resultados possíveis, e uma é inconclusiva;
- nenhuma leitura depende de juízo;
- o zero sem erro só conclui quando o desenho o torna inequívoco;
- o que se pede para observar e registrar basta para outra pessoa refazer a leitura;
- as dependências estão declaradas e não há ciclo;
- todo elemento não verificado tem sondagem ou motivo.
