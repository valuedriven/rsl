# Plano de Desacoplamento de Código Legado (Python + Zotero)
**Abordagem:** DDD Estratégico + Arquitetura Hexagonal + Skills Tech Leads Club (TLC)  
**Domínio:** Revisões Sistemáticas de Literatura (RSL)

---

## Visão Geral da Arquitetura Alvo

O objetivo deste plano é eliminar o acoplamento direto entre as regras científicas da Revisão Sistemática de Literatura e a infraestrutura externa (Zotero, arquivos RIS, sintaxes de bases científicas), organizando o projeto em **Bounded Contexts** independentes:

```text
src/
├── protocol/                  # Bounded Context: Protocolo & Planejamento
│   ├── domain/                # Entidades puras: Protocolo, QuestaoPesquisa, Criterio
│   └── application/           # Casos de uso: validar_protocolo, exportar_guia
├── search_engineering/        # Bounded Context: Core Domain (Engenharia de Busca)
│   ├── domain/                # Termo, ExpressaoBooleana, RegrasSintaxeBase
│   └── application/           # Gerador de strings e tradutor de sintaxe por base
├── corpus_management/         # Bounded Context: Acervo e Integração
│   ├── domain/                # ReferenciaBibliografica, DocumentoAnexo (modelo limpo)
│   ├── ports/                 # Interfaces (Protocols/ABCs): RepositorioCorpusPort
│   └── adapters/              # Camada Anticorrupção (ACL)
│       ├── zotero_acl.py      # Traduz modelo limpo <-> Zotero (API local / Connector / RIS)
│       └── ris_parser.py      # Converte RIS bruto -> ReferenciaBibliografica
└── screening/                 # Bounded Context: Triagem & Seleção
    └── domain/                # EstudoCandidato, DecisaoTriagem, MotivoExclusao
```

---

## Fase 0: Preparação do Ambiente e Governança do Agente
Configurar o agente de IA para operar com contexto enxuto e carregamento sob demanda (*Progressive Disclosure*).

* **Skills TLC:** `coding-guidelines`

### Passos
- [ ] **0.1. Instalar as Skills da TLC** na raiz do repositório:
  ```bash
  npx @tech-leads-club/agent-skills install -s tlc-spec-driven tlc-spec-lean coding-guidelines docs-writer
  ```
- [ ] **0.2. Criar `AGENTS.md` minimalista** (máx. 20 linhas) contendo apenas:
  - Comandos de execução, testes (`pytest`) e qualidade (`ruff`, `mypy`).
  - Regra de arquitetura: *Domínios (`domain/`) não podem importar bibliotecas de I/O, HTTP ou Zotero*.
  - Regra de segurança: *Nunca executar testes automatizados apontando para a pasta de dados real do Zotero*.

---

## Fase 1: Arqueologia do Legado e Blindagem (Harness de Segurança)
Registrar o comportamento atual do sistema antes de alterar ou mover código.

* **Skills TLC:** `tlc-spec-lean`

### Passos
- [ ] **1.1. Mapear Acoplamento e Linguagem Ubíqua:**
  - Auditar scripts existentes identificando todas as chamadas ao Zotero (`localhost:23119`, SQLite, manipuladores RIS, caminhos de PDFs) e tags usadas como estado de triagem.
  - Listar onde regras de negócio (montagem de strings, critérios PICO/PCC) estão misturadas com código de infraestrutura.
- [ ] **1.2. Criar Suíte de Testes de Caracterização (`pytest`):**
  - Capturar entradas e saídas reais do código legado (ex.: arquivo RIS de amostra $\rightarrow$ payload enviado ao Zotero; lista de termos $\rightarrow$ string de busca gerada).
  - Isolar chamadas de rede/disco com *mocks* para garantir execução rápida e determinística.

---

## Fase 2: Isolamento do Zotero via Camada Anticorrupção (ACL)
Impedir que detalhes internos do Zotero (coleções, *itemKeys*, tags, JSON do Connector) contaminem o núcleo da RSL.

* **Skills TLC:** `tlc-spec-driven`, `coding-guidelines`

### Passos
- [ ] **2.1. Iniciar Spec de Extração (`tlc-spec-driven`):**
  - Executar o ciclo *Specify $\rightarrow$ Design $\rightarrow$ Tasks $\rightarrow$ Implement* focado exclusivamente na interface entre a RSL e o Zotero.
- [ ] **2.2. Modelar Domínio Limpo de Corpus (`corpus_management/domain`):**
  - Criar `dataclasses` puras: `ReferenciaBibliografica`, `DocumentoAnexo` e `StatusSincronizacao`.
- [ ] **2.3. Definir a Porta (`corpus_management/ports`):**
  - Criar `RepositorioCorpusPort` usando `typing.Protocol` com métodos orientados ao negócio:
    - `importar_referencias(refs: list[ReferenciaBibliografica]) -> ResultadoImportacao`
    - `listar_candidatos() -> list[ReferenciaBibliografica]`
    - `registrar_decisao_triagem(ref_id: str, decisao: DecisaoTriagem) -> None`
- [ ] **2.4. Implementar o Adaptador ACL (`corpus_management/adapters/zotero_acl.py`):**
  - Migrar todo código legado de comunicação com Zotero e parsing de RIS para dentro do adaptador, traduzindo `ReferenciaBibliografica` $\leftrightarrow$ formato Zotero.
- [ ] **2.5. Aplicar *Strangler Fig*:**
  - Redirecionar os scripts antigos para consumirem o `zotero_acl.py` e validar com a suíte de caracterização da Fase 1.

---

## Fase 3: Extração do Core Domain (Engenharia de Busca e Protocolo)
Extrair a inteligência metodológica da RSL para pacotes Python puros, sem dependências externas.

* **Skills TLC:** `tlc-spec-driven`, `docs-writer`

### Passos
- [ ] **3.1. Extrair Contexto de Protocolo (`protocol/`):**
  - Abrir spec dedicada via `tlc-spec-driven`.
  - Migrar estruturas de questões de pesquisa (PICO/PCC), critérios de inclusão/exclusão (`CE1..CEn`) e validações metodológicas para objetos imutáveis e funções puras.
- [ ] **3.2. Extrair Contexto de Engenharia de Busca (`search_engineering/`):**
  - Abrir spec dedicada via `tlc-spec-driven`.
  - **Camada Pura (`domain/`):** Isolar gerenciamento de termos, sinônimos, lematização e construção da árvore booleana lógica.
  - **Adaptadores de Sintaxe:** Separar os tradutores específicos de cada base científica (Scopus, Web of Science, ERIC, BRAPCI) que convertem a árvore booleana pura na string parametrizada da base.
- [ ] **3.3. Criar Casos de Uso Orquestradores (`application/`):**
  - Implementar serviços de aplicação que conectam os contextos sem acoplá-los (ex.: `ExecutarCicloDeBuscaUseCase` recebe `Protocolo`, gera strings via `search_engineering` e persiste via `RepositorioCorpusPort`).
- [ ] **3.4. Documentar Context Map (`docs-writer`):**
  - Gerar documentação técnica descrevendo os contratos entre contextos e as regras de negócio puras extraídas.

---

## Fase 4: Extração da Triagem e Descomissionamento do Legado
Desacoplar a avaliação dos estudos e remover o código monolítico remanescente.

* **Skills TLC:** `tlc-spec-lean`, `docs-writer`

### Passos
- [ ] **4.1. Extrair Contexto de Triagem (`screening/`):**
  - Criar entidades `EstudoCandidato`, `DecisaoTriagem` e `MotivoExclusao`.
  - Manter a lógica de avaliação de elegibilidade em Python puro e delegar a gravação de tags/coleções no Zotero à `RepositorioCorpusPort`.
- [ ] **4.2. Remover Wrappers Legados e Validar Cobertura:**
  - Eliminar os redirecionamentos temporários (*Strangler Fig*) e arquivos monolíticos obsoletos.
  - Garantir que testes unitários dos domínios (`protocol`, `search_engineering`, `screening`) rodem 100% em memória e manter testes de integração isolados para `zotero_acl.py`.

---

## Matriz Resumo de Execução

| Fase | Objetivo Principal | Entregável Chave | Skills TLC |
| :--- | :--- | :--- | :--- |
| **0. Setup** | Configurar agente e regras arquiteturais | `AGENTS.md` + CLI instalada | `coding-guidelines` |
| **1. Blindagem** | Mapear legado e travar comportamento | Suíte `pytest` de caracterização | `tlc-spec-lean` |
| **2. ACL Zotero** | Isolar Zotero/RIS atrás de contratos | `RepositorioCorpusPort` + `zotero_acl.py` | `tlc-spec-driven`, `coding-guidelines` |
| **3. Core Domain** | Purificar Protocolo e Engenharia de Busca | Pacotes `protocol/` e `search_engineering/` | `tlc-spec-driven`, `docs-writer` |
| **4. Triagem** | Desacoplar seleção e limpar legado | Pacote `screening/` + testes unitários | `tlc-spec-lean`, `docs-writer` |
