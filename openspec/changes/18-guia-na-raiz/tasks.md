# Tarefas

## 1. Seção `[guia]` e arquivos

- [ ] 1.1 Criar a branch `18-guia-na-raiz` e o worktree `../rsl-guia` a partir do `main`
      (OPENCODE.md, "Git das changes").
- [ ] 1.2 `git mv docs/protocolo/guia_execucao.md guia/fluxo.md`. Extrair de `guia/fluxo.md`,
      sem reescrever o texto, as seções "Índices da localização dos estudos" →
      `guia/indices_localizacao.md`, "Conferências transversais" →
      `guia/conferencias_transversais.md`, "Catálogo de apoio" → `guia/catalogo_de_apoio.md`;
      o bloco gerado sai do fluxo. No lugar de cada seção extraída, uma linha de remissão por
      chave (`[guia] indices` etc.). Ajustar no texto de `catalogo_de_apoio.md` a frase sobre o
      bloco entre marcadores.
- [ ] 1.3 `config.toml`: seção `[guia]` (`pasta`, `fluxo`, `conferencias`, `indices`, `apoio`,
      `catalogo`), com comentários; retirar a chave do guia de `[protocolo]`.
      `src/rsl/config.py`: `ESQUEMA` e regras de pasta versionada e fechada com `[guia]`.
      Grupos `configuracao` e `entidades`. Cenários de `organizacao-por-entidades`.
- [ ] 1.4 `avaliacao/etapa.py` (~67): evidência passa a `guia.fluxo`.
- [ ] 1.5 Rodar o autoteste completo e commitar o bloco.

## 2. Catálogo em arquivo próprio

- [ ] 2.1 `src/rsl/catalogo.py`: `carrega` lê as chaves autorais de `[guia]` (passos do
      `fluxo`, citações de todos), com o arquivo em cada mensagem; retirar a lógica dos
      marcadores; `--gravar` grava `[guia] catalogo` inteiro, atômico, sem tocar os autorais;
      sem `--gravar`, compara o arquivo inteiro com a geração (ausente = defasado). Atualizar a
      gramática do guia no cabeçalho e em `projeto mostrar --gramatica`.
- [ ] 2.2 `src/rsl/autoteste/catalogo.py`: casos dos marcadores substituídos pelos cenários
      "Arquivo do catálogo editado à mão", "Fluxo alterado sem regravar", "Ajuda de comando
      alterada sem regravar", "Falha sem gravação" e "Guia ausente" (`[guia] fluxo`); cada um
      falha com a conferência desligada. Grupo `catalogo`.
- [ ] 2.3 Gerar `guia/catalogo.md` com `projeto gerar --catalogo --gravar` e conferir que
      `projeto gerar --catalogo` sai OK.
- [ ] 2.4 Rodar o autoteste completo e commitar o bloco.

## 3. Catálogo no estado do projeto

- [ ] 3.1 `avaliacao/registro.py`: verificação `catalogo_atual` (executa a conferência do
      catálogo sem gravar) e `COMANDOS["catalogo_atual"] = "projeto gerar --catalogo"`.
      `docs/gestao/avaliacao.toml`: componente `GUIA`, aresta `GUIA → CAT`, construção,
      `acao = "regenerar"`, `comando = "projeto gerar --catalogo"`. Conferir
      `projeto validar --dependencias` e `projeto avaliar` antes e depois; relatar no commit
      qualquer mudança de índice ou cobertura.
- [ ] 3.2 Casos no grupo `avaliacao`: com o catálogo defasado injetado, `projeto mostrar
      --falhas` o lista entre as conferências reprovadas; `projeto atualizar` o lista com o
      comando; `projeto atualizar --gravar` o regrava e a conferência seguinte sai OK. Cada
      caso falha com a verificação desligada (cenário "Relato desligado").
- [ ] 3.3 Rodar o autoteste completo e commitar o bloco.

## 4. Remissões

- [ ] 4.1 Trocar a chave antiga do guia pela de `[guia]` correspondente em
      `.agents/skills/{revisar-projeto,adaptar-base,sondar-base,avaliar-busca}/SKILL.md`,
      `README.md`, `docs/gestao/introducao.md` e nas specs não cobertas pelos deltas; varrer o
      repositório pelo nome antigo do arquivo e da chave (fora de `openspec/changes/archive`).
      Rodar `projeto validar --configuracao`, `projeto gerar --catalogo` e `protocolo validar`.
- [ ] 4.2 Rodar o autoteste completo e commitar o bloco.

## Workflow follow-up

- Arquivar (sync das specs `catalogo-de-apoio`, `organizacao-por-entidades`,
  `interface-de-comando`; merge no `main`; exclusão do worktree e da branch).
