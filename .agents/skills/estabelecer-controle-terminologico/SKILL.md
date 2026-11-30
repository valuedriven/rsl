---
name: estabelecer-controle-terminologico
description: "Estabelece o controle terminológico (M3/E1): consulta os instrumentos de controle declarados, registra a evidência e atribui estatuto a cada termo — descritor autorizado, equivalente USE/UP, não localizado ou pendência. Use ao validar vocabulário, consultar tesauro, decidir se um termo pode ser apresentado como descritor, recomendar termo em outro idioma, ou tratar de TBCI, UNESCO Thesaurus, ERIC Thesaurus e Brased."
---

# Validação de vocabulário controlado

Esta skill existe porque é aqui que se inventa dado sem perceber. Um modelo de
linguagem produz com facilidade um descritor plausível e inexistente, e numa revisão
sistemática isso contamina o registro e destrói a reprodutibilidade.

## 1. A regra única, para as quatro facetas

- **Os instrumentos de cada faceta são os que o protocolo declara** na tabela da seção
  "Instrumentos para controle terminológico" (coluna `FCTs`). Não se presume instrumento
  por idioma nem por faceta: o que não está na tabela não é instrumento de linha alguma dos
  registros.
- **O que é propriedade do instrumento** — sigla, modo, caminho e idiomas que cobre — está
  na mesma linha da tabela (forma em `python3 -m rsl documentos gramatica`). Cada termo é planejado para cada instrumento
  da sua faceta que cubra o seu idioma.
- **`Caminho` é o endereço do serviço consultado**, não referência de relato. Admite o
  marcador `{idioma}`, trocado por cada idioma da coluna `Idiomas` (o endereço resolvido);
  sem ele, o mesmo endereço vale para todos os idiomas. Outro marcador entre chaves reprova
  a leitura. O código não fixa endereço de instrumento: mudar o `Caminho` muda a consulta.
- **Instrumento `Automático`** é consultado por um único cliente do serviço TemaTres
  (`services.php`), no endereço resolvido, qualquer que seja a sigla.
- **Instrumento `Manual`** gera pendência de validação manual derivada do protocolo, e não
  linha no resultado técnico: consulta-se à mão e registra-se a decisão no arquivo de
  decisões. Pendente não é "não encontrado".
- **Linha que deixou de valer volta a aguardar consulta.** Linha sem `decisao_ReT` de
  instrumento `Automático`, pendente de validação manual ou consultada fora do endereço
  resolvido vigente, ou não localizado no instrumento sem `sugestao_similar`, é reaberta na
  reconstrução dos registros; a evidência anterior continua na linha até a reconsulta, que
  a **substitui**: quem quiser guardá-la copia antes. Com `decisao_ReT`, a linha é
  preservada e listada na saída: decidir se a decisão se mantém sobre a evidência de outro
  endereço.

## 2. A distinção que a regra preserva

> Um termo **pode** ser usado na estratégia de busca sem validação terminológica — a
> busca não depende de autoridade. E **não pode** ser apresentado como descritor
> autorizado sem o registro da consulta que o confirmou.

### 2.1 A linha do termo é híbrida

A linha do CT não é distância conceitual nem grau de confiança. Só "Descritores
correspondentes" afirma autoridade e, por isso, só ela é estrita: termo nessa linha sem
decisão de descritor reprova, e descritor decidido fora dela também. "Termo livre" e
"Termos sinônimos ou relacionados" são declarações editoriais de proveniência — das
referências adotadas e da prática de busca — e a validação que as contradiz é **relatada**,
não reprovada.

- **USE/UP é o mesmo conceito com outro rótulo.** A entrada não preferida remete ao
  descritor preferido; por isso, USE/UP recomenda "Termos sinônimos ou relacionados".
- **TR é conceito relacionado, não sinônimo.** Compartilha o domínio, mas não é outro nome
  do mesmo conceito; também recomenda "Termos sinônimos ou relacionados", e a decisão de
  incluí-lo é do ReT.
- **TG e TE são conceitos hierarquicamente vizinhos**, não equivalentes: a recomendação os
  mostra como candidatos, sem grupo sugerido.
- **"Termo livre" é reservado ao ReT.** A ferramenta não o recomenda, e o termo sem decisão
  não tem linha imposta: ausência de decisão não é decisão de termo livre.
- **A autoridade não atravessa a língua.** O descritor confirmado em `pt` não autoriza a
  forma em `en` ou `es`; cada idioma se valida no instrumento que o cobre. `termos
  recomendar` propõe candidatos na língua-alvo, mas não transfere a decisão.
- **A conferência entre idiomas é lexical.** Ela compara a forma normalizada e não pareia
  formas diferentes do mesmo conceito; silêncio do relatório não é ausência de problema
  semântico.

Duas consequências operacionais:

- **Retorno não vazio numa base é evidência de USO do termo na indexação. Só a página
  do tesauro é evidência de AUTORIDADE.** As duas não se substituem.
- **Retorno vazio numa sondagem por descritor não prova que o conceito não tenha
  descritor**: prova que aquela grafia não é ele. Na sondagem da ERIC, 13 de 15
  devolveram retorno e duas devolveram zero — e o zero não autoriza concluir ausência.

**Expansão terminológica assistida por IA exige validação humana** contra os instrumentos de
controle declarados, antes de entrar no protocolo.

## 3. Nunca registrar ausência por falha de consulta

**Linha sem evidência é pendência, não resultado.** Instrumento fora do ar, consulta
que não resolveu, página que não abriu: a linha permanece pendente, com o motivo. O
contrário — anotar "não encontrado" — produz uma afirmação que ninguém fez.

Toda consulta grava a **resposta bruta**. Validação sem evidência anexada não é
validação.

## 4. Os dois registros e a evidência embutida

O registro é dividido pelo critério de quem o edita:

- **`data/validacao_terminologica.toml`** (`[dados] validacao`): as decisões do ReT, uma
  tabela `[[decisoes]]` por termo, idioma e instrumento, com `faceta`, `idioma`, `termo`,
  `instrumento` e, quando houver, `decisao_ReT`, `justificativa_ReT` e `data_decisao`. É o
  único arquivo que se edita à mão, e só nesses três campos de decisão. A regravação
  normaliza o arquivo e descarta comentários escritos à mão.
- **`data/consultas_terminologicas.json`** (`[dados] consulta_terminologica`): o resultado
  técnico, um objeto por chave consultada (ou interrompida), com a resposta do instrumento e
  a **evidência embutida**: o campo `evidencia` (`recuperado_em` e `payload`, a resposta
  bruta da consulta vigente). Não se edita à mão; a ausência de um objeto significa
  "aguardando consulta". Nenhum arquivo à parte guarda a evidência, e o arquivo tem só a
  vigente: linha consultada sem `evidencia` reprova.

`termos exportar` reconstrói os dois registros e `termos importar` os reconcilia com o
protocolo, preservando as decisões das chaves do protocolo. A sincronização parte sempre
dessas chaves: a decisão e a linha técnica de termo retirado são removidas, e com a linha sai
a evidência, sem histórico de termos. A linha reaberta mantém a evidência até a reconsulta,
que a substitui.

- **Correspondência exata pelo rótulo preferido** no instrumento, sem distinção de caixa e
  de espaços, é proposta como descritor (decisão do pesquisador).
- **Correspondência exata pela entrada não preferida** é o mesmo conceito com outro rótulo:
  a proposta é de **equivalente USE/UP**, com recomendação "Termos sinônimos ou
  relacionados". O rótulo e o identificador são os do preferido a que a entrada remete.
- **Sem correspondência exata**, o termo inteiro vai à consulta `suggestDetails` do serviço,
  que devolve, com identificador, os termos do instrumento (preferidos ou entradas de não
  preferido) em que **alguma palavra começa** pelo termo — não é prefixo do rótulo inteiro.
  Um **único item**, qualquer que seja a forma (preferido ou entrada não preferida) e a
  posição do termo no rótulo: a linha é **candidato por similaridade (a conferir pelo ReT)**, e
  rótulo, identificador, forma e relações são do **candidato**, não do termo
  (`observacao_tecnica` o diz). **Vários itens**: o cliente não escolhe; todos os devolvidos
  vão para `sugestao_similar`, por longa que seja a lista, a linha fica não localizada no
  instrumento, e `observacao_tecnica` registra quantos vieram e a contagem declarada pelo
  serviço, que pode limitar a lista. **Nenhum item**: não localizado no instrumento. O código
  não mede proximidade nem trunca o termo. O candidato é pista para o ReT, nunca descritor
  por si: a proposta não impõe a linha, e o termo sem decisão não é apresentado como "Termo
  livre" — essa é uma decisão do ReT.
- **Termo não localizado não é conceito ausente.** A consulta não acha diferença fora do
  início das palavras (`knowledge organization` na UNESCO); termo de uma palavra devolve
  dezenas de itens sem ordem de proximidade.
- **`sugestao_similar`** só se preenche em linha sem correspondência exata: cada item como
  `entrada [id]`, ou `entrada → preferido [id]` quando casou pela entrada não preferida,
  separados por `;`, ou `(o serviço não sugeriu termo)`. Ela **nunca fica vazia** em linha consultada
  sem correspondência exata, porque é o que distingue "consultada sem sugestão" de "nunca
  consultada": linha não localizada, sem decisão e com a coluna vazia volta a aguardar
  consulta em `termos exportar`.
- **`forma_no_instrumento`** registra `preferido` ou `não preferido` só quando a resposta
  do serviço o informa; quando não informa, fica vazia e `observacao_tecnica` o diz. A
  forma nunca se infere (por exemplo, de `fetchAlt` vazio).
- **`versao_instrumento`** traz título e `lastMod` declarados pela instância em
  `fetchVocabularyData`: as instâncias são cópias, e o relato declara a data da cópia. É ela o
instrumento de controlo, e **não se duplica em documento algum** — o protocolo (`docs/03`) declara a
regra e aponta para ela.

## 5. Geração e execução

Os comandos, nesta ordem:

| Comando | O que faz |
| --- | --- |
| `python3 -m rsl termos sondar` | consulta cada endereço resolvido de cada instrumento `Automático`, um por idioma: metadados do vocabulário, termos de prova naquele idioma e um termo inexistente; mostra se a resposta distingue termo não preferido e os itens de `suggestDetails` de cada termo, inclusive do inexistente. Não grava. **Obrigatório antes de tudo** |
| `python3 -m rsl termos exportar` | reconstrói os dois registros a partir do protocolo, sem rede, reabrindo as linhas que deixaram de valer; remove a decisão e a linha técnica, com a evidência embutida, de chave retirada; não decide nada |
| `python3 -m rsl termos validar SIGLA` | consulta, no endereço resolvido, os termos ainda sem estatuto do instrumento `Automático` de sigla SIGLA; grava o resultado técnico, com a evidência embutida, nunca o arquivo de decisões. `termos validar todos --faceta 1` consulta todos os instrumentos `Automático`, restrito a uma faceta |
| `python3 -m rsl termos importar` | reconcilia os dois registros com o protocolo, preservando as decisões de chave do protocolo e removendo a decisão e a linha técnica, com a evidência embutida, de chave retirada |
| `python3 -m rsl termos recomendar TERMO ORIGEM ALVO [--faceta FCTn]` | consulta as relações do termo de origem e os instrumentos `Automático` do idioma-alvo; imprime candidatos com identificador, instrumento, tipo de relação (USE/UP, TG, TE ou TR) e grupo sugerido. Não grava e não decide. `--faceta` serve ao termo que ainda não está no quadro ou que consta de mais de uma faceta |

**`termos recomendar` é sonda, não gravação.** Ela não altera o protocolo, não registra
decisão e não preenche `decisao_ReT`; a inclusão no quadro é ato do pesquisador, e o agente
edita o `.md` só com autorização expressa dele. Antes do primeiro uso de um instrumento de
língua-alvo, `termos sondar`, e a leitura da sonda vigente é a evidência. **Ausência de
candidato não é ausência de equivalente**: a consulta é pela forma, e a correspondência
semântica entre idiomas não é verificada pela máquina.

Uma requisição por vez, com pausa; bloqueio, verificação anti-robô, limite ou resposta fora
do formato interrompem na hora, com FONTE_EXTERNA, sem nova tentativa. Retomar é decisão
do pesquisador.

A resposta bruta de cada consulta é gravada no campo `evidencia` da linha do resultado
técnico: **linha consultada sem evidência é linha inválida**. O script recupera e registra;
não exclui, não reescreve termo e não preenche `decisao_ReT`.

Campos do resultado técnico que sustentam a decisão: `instrumento`, `consultado_em`,
`status_proposto`, `rotulo_autorizado`, `forma_no_instrumento`, `sugestao_similar`,
`evidencia`, `url_consultada`. A decisão do ReT fica no arquivo de decisões:
`decisao_ReT`, `justificativa_ReT`, `data_decisao`. A decisão final e a incorporação de
termos relacionados e específicos são do ReT com a Validação Temática — a ferramenta
recupera e registra.

Estado corrente: verificar no arquivo de decisões e no resultado técnico, e em
`python3 -m rsl projeto pendencias`; não presumir que a validação foi executada.

## 6. Antes do primeiro uso de um instrumento

**Sondagem de sintaxe obrigatória**, com contagem e captura. Nunca supor que o
instrumento aceita o que a documentação diz — a medição já contradisse a documentação
em duas bases deste projeto.

Vale também para `termos recomendar`: antes do primeiro uso com o instrumento de uma
língua-alvo, `termos sondar` mostra se a busca devolve termos do idioma, se distingue
preferido de não preferido e o que `suggestDetails` devolve. A recomendação não decide
quando não há candidato: a ausência é da consulta, não do conceito.

Leitura da sonda de 2026-11-30, sem gravação: TBCI, UNESCO (en e es), ERIC e Brased
responderam HTTP 200 e distinguiram termo preferido de entrada não preferida. O
`suggestDetails` devolve itens quando o termo está na língua do serviço (ERIC, `educational`,
48 itens; Brased, `educação`, 50), mas devolve zero quando o termo de uma língua é levado ao
serviço de outra — a consulta **não traduz**. É por isso que a recomendação parte das
relações do termo de origem e ainda assim pode não achar candidato: a ausência é daquela
consulta, não do conceito.

## 7. Ao concluir

Termo que passe a descritor autorizado muda o que se pode **afirmar**, não
necessariamente o que a busca recupera. Se a forma autorizada diferir da usada e for
incorporada à string, a alteração é **de busca**: exige reexecução e novo teste de
aderência. Registrar o alcance no histórico (`data/historico.md`) — `registrar-decisao`.
