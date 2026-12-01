# Proposal

## Why

O passo M3/E1 › Estabelecer o controle terminológico cita cinco comandos soltos (`termos
sondar`, `exportar`, `validar SIGLA`, `importar`, `recomendar`), a ordem entre eles fica
por conta do pesquisador, e a conferência da consistência do quadro mora em outro comando
(`documentos conferir`). O registro tem dois arquivos com chave por termo × instrumento
(decisões em TOML, resultado técnico em JSON com a resposta bruta embutida). Quem decide
precisa cruzar linhas de instrumentos diferentes para o mesmo termo, e uma decisão pode
recair sobre o que um instrumento devolveu, e não sobre o termo. O exemplo é
`educational practices`: na UNESCO, a única sugestão foi `Child rearing`, e mesmo assim a
linha tem decisão `descritor`.

## What Changes

- **BREAKING** `termos validar` passa a ser o comando único do passo, sem sigla:
  - sem parâmetro, ou com `--listar`: lista sem acessar a rede e sem gravar;
  - com `--gravar`: consulta o que falta, grava e lista.

  Uma execução percorre seis fases:
  1. consistência interna do quadro, com as mesmas regras de `documentos conferir`;
  2. proposta de padronização da forma dos termos (número, hífen, caixa), só relatada;
  3. proposta de termos em outros idiomas, só impressa, nunca gravada;
  4. busca de descritor e sinônimo nos instrumentos declarados;
  5. gravação, quando houver `--gravar`;
  6. listagem.

  A sonda vira pré-checagem do endereço antes da primeira consulta.
- **BREAKING** Saem os subcomandos `termos sondar`, `termos exportar`, `termos importar` e
  `termos recomendar`. O que eles faziam passa a ser parte de `termos validar`.
- **BREAKING** O registro passa a ser **um TOML, com uma tabela por termo do quadro**,
  identificada por faceta, idioma e termo. Ele fica sincronizado com o quadro por
  construção, sem termo a mais nem a menos. Cada tabela traz:
  - o que o script preenche: termo encontrado, instrumento, data da consulta, recomendação
    (`descritor` ou `sinônimo`) e os resultados listados quando não houver descritor;
  - o que o pesquisador preenche: parecer do ReT (`ok` ou `não`) e, opcionalmente, o termo
    ajustado.

  O script nunca recomenda "termo livre".
- **BREAKING** Sai o resultado técnico em JSON e, com ele, a chave
  `[dados] consulta_terminologica`, a evidência embutida, a regra de reabertura por
  endereço e o domínio `descritor | sinônimo ou relacionado | termo livre` da decisão do ReT.
  A resposta bruta é temporária: a rastreabilidade exigida vai até o parecer do ReT e fica
  no registro (instrumento, termo encontrado, data).
- **Os instrumentos são consultados na ordem da tabela do protocolo.** A busca para no
  primeiro instrumento que devolve o termo como descritor. Se nenhum devolver, todos são
  consultados e os resultados de todos vão para a lista do termo, para o pesquisador decidir.
- **Congelamento.** Termo com data de consulta não é consultado de novo. Para reconsultar,
  o pesquisador apaga o resultado do termo no registro.
- **Linha esperada no CT** passa a vir de recomendação + parecer:
  - `ok` + `descritor` exige "Descritores correspondentes", nos dois sentidos (estrito);
  - `ok` + `sinônimo` recomenda "Termos sinônimos ou relacionados" (divergência relatada);
  - `não`, ou recomendação vazia, não impõe linha.
- **`--gravar` aplica ao quadro as consequências do registro** (revisão de 2026-12-01, por
  decisão do pesquisador): substitui o termo pelo termo adotado, com a tabela do registro
  transferida a ele, move o termo para a linha esperada e regenera as STRs. A substituição
  que repetiria termo do quadro e a linha do termo com parecer `não` ficam a decidir à mão.
  Incluir e retirar termo continuam atos do pesquisador.
- **A listagem mostra só as pendências**, com o primeiro dos termos recomendados de cada
  termo; a lista inteira fica no registro.
- **Migração.** Os pareceres existentes são descartados. Os resultados do JSON atual são
  convertidos sem rede, pela regra nova de precedência, e entram congelados. O termo que
  a conversão não reproduz com exatidão fica aguardando consulta. O JSON é apagado só
  depois que o registro novo estiver completo e aprovado na conferência.
- O passo em `docs/procedimentos.md` passa a citar só `termos validar`, e a skill
  `estabelecer-controle-terminologico` passa a dar a visão geral e a ordem das fases.

O que a change **não** faz:

- não altera o quadro terminológico nem as STRs;
- não muda a consulta ao TemaTres (busca exata, `suggestDetails`, uma requisição por vez,
  interrupção por fonte externa sem nova tentativa);
- não grava candidatos de outros idiomas, porque eles ainda não são termos do quadro;
- não inclui nem retira termo do quadro (só substitui pelo termo adotado e muda de linha).

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `validacao-terminologica`: registro único por termo, sincronização com o quadro,
  precedência entre instrumentos, congelamento, recomendação e parecer, linha esperada,
  comando único com fases, padronização e outros idiomas. Saem o resultado técnico, a
  evidência embutida, a reabertura e os subcomandos absorvidos.
- `interface-de-comando`: lista de subcomandos canônicos; `termos validar` sem sigla, com
  `--gravar` e `--listar`; os subcomandos retirados são recusados; `[dados]
  consulta_terminologica` passa a ser chave retirada; cenários de nome do registro.
- `catalogo-de-apoio`: os cenários de exemplo que citam a sinopse
  `termos validar [--faceta FACETA] SIGLA`.

## Impact

- Código: `src/rsl/termos/` (`validacao.py`, `registro.py`, `decisao.py`,
  `planejamento.py`), `src/rsl/__main__.py`, `src/rsl/coerencia.py`, `src/rsl/config.py`,
  `src/rsl/contexto.py`, `src/rsl/dados.py` e os autotestes `validacao`, `dados`,
  `configuracao` e `nomes_antigos`.
- Configuração: `config.toml` perde `[dados] consulta_terminologica`; `[dados] validacao`
  passa a apontar o registro único.
- Dados: `data/validacao_terminologica.toml` muda de forma; `data/consultas_terminologicas.json`
  é retirado depois da migração; a PD41 em `data/pendencias.json` é revista.
- Documentos: `docs/procedimentos.md` (passo e bloco do catálogo regenerado), `README.md`,
  as skills `estabelecer-controle-terminologico`, `gerar-strings-de-busca` e
  `destacar-termos-da-questao`, e `data/historico.md` (decisão arquitetural, por
  `registrar-decisao`).
- Fonte externa: só os termos ainda não consultados vão à rede.
- Transição: até o ReT preencher os pareceres, o termo que hoje está em "Descritores
  correspondentes" fica sem `ok` + `descritor` e reprova em `documentos conferir`. Isso foi
  aceito como consequência do descarte dos pareceres.
