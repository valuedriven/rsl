# Tasks

## 1. Linha de base

- [x] 1.1 Antes de editar, rodar `python3 -m rsl catalogo gerar`, `python3 -m rsl documentos conferir` e `python3 -m rsl projeto autoteste`; registrar na conversa as reprovações já existentes, para comparar com a conferência final

## 2. Código e autoteste

- [x] 2.1 Em `src/rsl/termos/validacao.py`, acrescentar à listagem a seção das STRs, depois dos blocos, com `geracao.diferencas` e `geracao.descreve`, sem criar `Problema` nem alterar o código de saída; verificar numa cópia com STR editada à mão que a seção aparece e o código continua o dos blocos
- [x] 2.2 Em `src/rsl/termos/validacao.py`, fazer `edita_protocolo` regenerar as STRs divergentes mesmo sem ação no quadro, reler o protocolo, conferir a atribuição única, gravar uma única vez e devolver a contagem de STRs regravadas; verificar numa cópia que `termos validar --gravar` corrige a STR sem tocar no quadro nem no restante do arquivo, e que `documentos conferir` deixa de reprovar
- [x] 2.3 Em `src/rsl/geracao.py`, mudar a mensagem de `problemas_str` para apontar `termos validar --gravar` como correção normal, com `strings gerar` para o detalhe; verificar a mensagem em `documentos conferir` e em `termos validar`
- [x] 2.4 Em `src/rsl/autoteste/validacao.py`, acrescentar os casos da seção (relato sem reprovação), da regeneração sem ação no quadro, da recusa por atribuição única e da recusa por protocolo alterado; verificar que cada caso falha quando a regra é desligada e passa com a regra ligada em `python3 -m rsl projeto autoteste`
- [x] 2.5 Em `src/rsl/autoteste/geracao.py`, comparar numa cópia o resultado de `strings gerar --gravar` e de `termos validar --gravar` sobre a mesma STR divergente; verificar que as duas produzem o mesmo texto e que a segunda não altera o quadro

## 3. Guia de procedimentos

- [x] 3.1 Em `docs/procedimentos.md`, absorver o passo “Gerar as strings de busca por faceta a partir do quadro terminológico” no passo “Estabelecer o controle terminológico”: levar a fonte, a seção das STRs e a skill subordinada, e retirar o passo separado; verificar que o guia não tem mais o título do passo das STRs
- [x] 3.2 Em `docs/procedimentos.md`, ajustar a abertura para três passos de adaptação, sem “a geração das STRs”; verificar que a contagem declarada coincide com a que `catalogo gerar` calcula
- [x] 3.3 Em `docs/procedimentos.md`, acrescentar `python3 -m rsl strings gerar` à tabela “Conferências transversais”, como diagnóstico detalhado e reparo manual, e deixar o `--gravar` fora do procedimento; verificar que `catalogo gerar` não acusa comando órfão nem comando sem âncora
- [x] 3.4 Em `docs/procedimentos.md`, mover `gerar-strings-de-busca` da tabela de skills principais para “Skills subordinadas”, ligada a `estabelecer-controle-terminologico`, e citá-la como `Skill:` no passo absorvente; verificar a conferência de papel e de subordinação do catálogo
- [x] 3.5 Em `docs/procedimentos.md`, na ordem do passo “Gerar o procedimento de busca de cada base”, trocar a referência a `strings gerar --gravar` por `termos validar --gravar`; verificar que o guia fora do bloco gerado não cita mais a gravação por `strings gerar`
- [x] 3.6 Regenerar o bloco do catálogo com `python3 -m rsl catalogo gerar --gravar`; verificar que o bloco passa a 63 + 3, que `strings gerar` aparece como transversal e que `gerar-strings-de-busca` aparece como subordinada

## 4. Skills

- [x] 4.1 Em `.agents/skills/estabelecer-controle-terminologico/SKILL.md`, acrescentar a seção das STRs e a regeneração pelo `--gravar` na visão geral, na ordem de trabalho e na conclusão; verificar que a skill não manda rodar `strings gerar --gravar` como caminho normal
- [x] 4.2 Em `.agents/skills/gerar-strings-de-busca/SKILL.md`, reescrever “Quando usar” e o diagnóstico para o papel subordinado: julgar a seção de `termos validar` e usar `strings gerar` como detalhe; verificar que a skill não descreve um passo próprio nem manda gravar por `strings gerar --gravar`
- [x] 4.3 Em `.agents/skills/destacar-termos-da-questao/SKILL.md`, atualizar as referências a `strings gerar` e à ordem para `termos validar` e `termos validar --gravar`; verificar que a skill não contradiz a ordem do guia
- [x] 4.4 Em `.agents/skills/gerar-procedimento-de-busca/SKILL.md`, atualizar a conferência da STR visual e a ordem para `termos validar` e `termos validar --gravar`, com `strings gerar` como detalhe; verificar que a ordem da skill começa na STR gravada
- [x] 4.5 Em `.agents/skills/revisar-projeto/SKILL.md`, atualizar a tabela do quadro/strings e as referências de auditoria para a seção de `termos validar` e `termos validar --gravar`; verificar que a auditoria não aponta um passo que não existe mais

## 5. README e histórico

- [x] 5.1 Em `README.md`, atualizar a descrição do controle terminológico, a linha da tabela do protocolo e a ordem de precedência para `termos validar --gravar`, com `strings gerar` como diagnóstico; verificar que o README não apresenta `strings gerar --gravar` como caminho normal
- [x] 5.2 Registrar a decisão em `data/historico.md` pela skill `registrar-decisao`: passo absorvido, seção de relato, regeneração pelo `--gravar`, `strings gerar` transversal e `gerar-strings-de-busca` subordinada; verificar que a entrada declara o alcance de método e de documentação

## 6. Conferências finais

- [x] 6.1 Rodar `python3 -m rsl catalogo gerar`, `python3 -m rsl documentos conferir` e `python3 -m rsl projeto autoteste`; comparar com a linha de base de 1.1 e verificar que as únicas diferenças são as esperadas pela mudança
- [x] 6.2 Rodar `openspec validate absorver-strings-no-controle-terminologico` e verificar que a change está válida, com os deltas de `validacao-terminologica` e `leitura-do-protocolo` aplicáveis

## Workflow follow-up

- Arquivar a change depois da revisão do pesquisador (`openspec archive`).
- Verificar o resultado arquivado e o bloco do catálogo no guia.
