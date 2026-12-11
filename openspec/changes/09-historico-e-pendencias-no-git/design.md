# Design

## Context

Ver `proposal.md` — Why. Estado no `main` em 2026-12-10:

- `config.py` declara `decisoes` e `pendencias` em `[gestao]`; a mensagem de retirada de
  `[dados] reservados` remete às duas chaves e fica como está até a 10.
- Só o panorama lê o registro de pendências (`avaliacao/estado.py`); o próximo passo usa as
  registradas como "pendências abertas". Nenhum subcomando lê o histórico.
- O arquivo de pendências tem 8 entradas abertas (`PDnn`), citadas em skills e documentos.
- A rubrica (`[gestao] avaliacao`) tem critérios manuais sobre decisões e pendências
  "registradas" (C04, R02).
- A 06 reescreve o `__main__.py` e a tabela de comandos; esta change parte do `main` depois
  do arquivamento dela.

## Goals / Non-Goals

**Goals:** nenhum arquivo, chave ou instrução de registro paralelo ao git; a chave antiga
reprova como desconhecida; pendências dos artefatos intactas.

**Non-Goals:** migrar o conteúdo dos dois arquivos; mudar `pendencias mostrar`.

## Decisions

1. **Saída do esquema, sem tabela de retiradas.** As duas chaves saem do esquema de
   `[gestao]` e não entram na tabela de chaves retiradas: vale o estado atual, e o histórico
   fica no git (change `10-sem-nomes-retirados`). Garantia por construção: o esquema fechado
   já recusa chave desconhecida em `[gestao]` com CONFIGURACAO, de modo que a chave antiga não
   passa despercebida. A mensagem de `[dados] reservados` e o requisito "Chaves retiradas
   pela organização por entidade" não se tocam aqui: a 10 remove os dois.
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
  git.
- A mensagem da chave antiga não aponta o substituto: só diz que a chave é desconhecida.
