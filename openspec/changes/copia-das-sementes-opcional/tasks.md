# Tasks

## 1. Aquisição sob demanda da cópia das sementes

- [ ] 1.1 Em `Contexto.zotero`, obter a cópia do Zotero quando ela não existir no disco,
  reutilizando `confere_sementes`, e ler a cópia presente sem conferir; cópia em memória
  continua intacta. Verificação: com a cópia removida e o Zotero simulado disponível, um
  comando que lê o protocolo segue e grava a cópia com o marcador.
- [ ] 1.2 Garantir que, com a cópia ausente e o acesso falhando, o comando saia com
  FONTE_EXTERNA (não DADOS), nomeando a via e a coleção, sem cópia parcial. Verificação: o
  cenário com o Zotero simulado desligado confere código, mensagem e ausência de arquivo.
- [ ] 1.3 Acrescentar ao autoteste os casos: cópia ausente e Zotero disponível obtém e segue;
  cópia ausente e Zotero desligado dá FONTE_EXTERNA; `projeto mostrar` com cópia presente e
  Zotero desligado não acessa; `projeto mostrar` sem cópia e com Zotero obtém; cópia em
  memória não acessa. Verificação: `autoteste executar` passa com os casos novos.
- [ ] 1.4 Desligar a aquisição sob demanda numa cópia do projeto e confirmar que os casos
  novos de 1.3 reprovam. Verificação: a execução falha nos casos esperados; religar e voltar
  a passar.
- [ ] 1.5 Atualizar o `README.md` (seções "Cópia conferida, `--force` e complemento" e
  "Temporários") e a ajuda de `sementes sincronizar` para dizer que a cópia é cache obtido
  sob demanda e que a ausência não é DADOS. Verificação: `documentos validar` em OK e nenhum
  texto promete DADOS por cópia ausente.

## 2. Verificação de integração

- [ ] 2.1 Com o Zotero local aberto, renomear `[temporarios] zotero` e rodar `configuracao
  mostrar`, `dados validar` e `projeto mostrar`; conferir que a cópia é reobtida e os
  comandos passam. Repetir com o Zotero fechado e conferir FONTE_EXTERNA. Verificação: os
  códigos de saída e a recriação da cópia conferem com a spec.
- [ ] 2.2 Rodar `autoteste executar`, `documentos validar` e `dados validar`. Verificação:
  todos em OK, e o autoteste cobre os cenários de cópia ausente e de cópia presente sem
  acesso.

## Workflow follow-up

- Arquivar a change depois da revisão e do autoteste aprovado, com a sincronização das specs
  e o merge no `main`, conforme `OPENCODE.md`.
- Remover a branch e o worktree da change no mesmo passo do arquivamento.
