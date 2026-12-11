# Design

## Context

Ver `proposal.md` — Why. Estado no `main` em 2026-12-10:

- `config.py` declara `decisoes` e `pendencias` em `[gestao]`; a mensagem de retirada de
  `[dados] reservados` remete às duas chaves.
- Só o panorama lê o registro de pendências (`avaliacao/estado.py`); o próximo passo usa as
  registradas como "pendências abertas". Nenhum subcomando lê o histórico.
- O arquivo de pendências tem 8 entradas abertas (`PDnn`), citadas em skills e documentos.
- A rubrica (`[gestao] avaliacao`) tem critérios manuais sobre decisões e pendências
  "registradas" (C04, R02).
- A 06 reescreve o `__main__.py` e a tabela de comandos; esta change parte do `main` depois
  do arquivamento dela.

## Goals / Non-Goals

**Goals:** nenhum arquivo, chave ou instrução de registro paralelo ao git; reprovação ruidosa
da chave antiga; pendências dos artefatos intactas.

**Non-Goals:** migrar o conteúdo dos dois arquivos; mudar `pendencias mostrar`.

## Decisions

1. **Retirada pela tabela de chaves retiradas.** As duas chaves entram na lista de retiradas
   da configuração, com mensagem que remete ao histórico do controle de versão, e a de
   `[dados] reservados` deixa de nomeá-las. Garantia por construção: a chave antiga não passa
   despercebida, e a conferência de caminho literal passa a cobrir o caminho antigo.
2. **Panorama com uma lista só.** Sai a leitura do arquivo; o próximo passo usa as
   pendências dos artefatos onde usava as registradas. O campo `pendencias_registradas` sai
   do JSON.
3. **Registro na mensagem do commit.** A skill `registrar-decisao` passa a orientar a
   mensagem do commit (decisão, alcance, fundamento, impacto lido de `dependencias mostrar`).
   Não se cria arquivo substituto.
4. **Pendências abertas saem com o arquivo.** Decisão do pesquisador, em 2026-12-10: as
   entradas abertas são excluídas junto com o arquivo, sem migração; o conteúdo fica no
   histórico do git.
5. **Rubrica.** C04 e R02 passam a falar de commit e de achado tratado, em vez de registro;
   é edição de redação do critério manual, sem mudar peso nem tipo.

## Risks / Trade-offs

- Pendência aberta excluída deixa de aparecer em qualquer relato; o pesquisador aceitou
  esse efeito (decisão 4).
- Consulta ao histórico passa a exigir `git log`; entradas antigas continuam no histórico do
  git e nas changes arquivadas.
