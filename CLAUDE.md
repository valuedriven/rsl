use @AGENTS.md

# Claude Code

Este projeto usa o OpenCode. O contrato está no `AGENTS.md`; as particularidades da
ferramenta, no `OPENCODE.md`. Este arquivo existe só para quem abrir o repositório no Claude
Code, que lê `CLAUDE.md` e não lê o `OPENCODE.md`.

A seção "Git das changes" do `OPENCODE.md` vale também aqui: commit na branch da change sem
pedir; merge no `main` só ao arquivar, e exclusão da branch e do worktree logo em seguida. Ler essa seção antes do apply e do arquivamento.

A seção "Execução autônoma das changes" do `OPENCODE.md` também vale aqui: o comando
`/executar-changes` a aciona, com os subagentes de `.claude/agents/`.
