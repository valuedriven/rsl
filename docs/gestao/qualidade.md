# 6\. Qualidade
| :---: |

| Mecanismos que PREVINEM o defeito (6.1) e que o MEDEM (6.2); em 6.3, o que neste objeto não é avaliação de qualidade. Havendo escolha, prevenir (6.1) prevalece sobre medir (6.2): a conferência só encontra o que já aconteceu. |
| :---- |

## 6.1 Garantia da qualidade — mecanismos preventivos

| Mecanismo | Contra que defeito atua | Quando opera |
| :---- | :---- | :---- |
| Dois revisores humanos independentes, em modo cego no Rayyan | Decisão de inclusão por julgamento único, não auditável | Nas três filtragens |
| Independência entre revisores e IA, declarada e operada | Ancoragem do revisor na classificação automática — a IA não é avaliador independente e a sua saída só se abre após o desbloqueio da rodada | 1ª filtragem |
| Controle terminológico paralelo entre Ciência da Informação e Educação | Perda de recall numa das tradições, por vocabulário de uma só comunidade | Módulo 3, Etapa 1 |
| Conjunto-semente composto ANTES da busca e por caminho independente dela | Expressão de busca que confirma o que já se esperava encontrar | Módulo 3, Etapas 1 e 2 |
| Sondagem de sintaxe obrigatória antes da primeira execução em cada base | String inexecutável, ou retorno truncado em silêncio por limite não declarado da base | Antes de cada execução inaugural |
| PRISMA como padrão do que relatar, com adaptação declarada item por item | Omissão de informação no relatório sob pressão de prazo | Módulo 4, Etapas 2 e 3 |
| Validação do protocolo por revisor expert antes da execução | Protocolo internamente coerente e, ainda assim, inadequado ao objeto | Marco da 2ª quinzena de novembro |

## 6.2 Controle da qualidade — mecanismos de medição

| Cada mecanismo produz NÚMERO, com limiar e consequência declarada; limiar não atingido aplica a consequência da última coluna e entra como emenda ao protocolo. |
| :---- |

| Medida | O que afere | Limiar | Consequência de não atingir |
| :---- | :---- | :---- | :---- |
| Recuperação das sementes | Recall das expressões de busca, sobre a união das bases | `limiar_recuperacao_sementes` (`config.toml`; o valor em uso sai em `python3 -m rsl projeto mostrar --configuracao`) | Revisão da estratégia de busca antes da busca definitiva, com registro de emenda ao protocolo |
| Índice kappa entre os dois revisores humanos | Concordância da decisão de triagem, sempre antes do desbloqueio do modo cego | Calculado nas TRÊS filtragens; nunca com a IA | Divergência vai a discussão e, remanescendo, ao VT, com a decisão registrada |
| Teste de fidelidade da derivação das expressões | Se a contagem calculada localmente coincide com a execução direta na base | Divergência até `divergencia_fidelidade` (`config.toml`; o valor em uso sai em `python3 -m rsl projeto mostrar --configuracao`) | A derivação local é abandonada e as expressões passam a ser executadas uma a uma |
| Conferência de coerência entre as expressões de busca | Se as relações de continência declaradas no protocolo (`[protocolo] expressoes`) se verificam no retorno de cada base | Relações do protocolo | Reexecução na base e registro do defeito. NECESSÁRIA E NÃO SUFICIENTE |
| Rastreabilidade entre quadro terminológico e strings | Se todo termo usado em string tem contrapartida no quadro da sua faceta | Zero termos sem contrapartida | A conferência do procedimento de busca é RECUSADA pela guarda, e não há saída a conferir |
| Dupla passagem de deduplicação | Duplicatas remanescentes após DOI e título, e depois por semelhança semântica | Par duvidoso NÃO é fundido | O par permanece como dois registros e a decisão é registrada |
| Fração cega nas exportações | Registros sem resumo **e** sem palavras-chave, que cegam o casamento além do título | Registros sem os dois campos / registros da exportação, por base | A fração cega é reportada como limitação daquela base, e não silenciada |

## 6.3 Adaptação do PRISMA e avaliação dos artefatos

| Adaptação declarada: cada item da lista PRISMA é classificado numa de três classes, registradas item por item na seção de métodos do relato: |
| :---- |

| •  APLICÁVEIS SEM ADAPTAÇÃO — a maioria: fontes, estratégia de busca, critérios de elegibilidade, processo de seleção, processo de extração, fluxo de identificação e triagem, registro do protocolo, financiamento e conflitos de interesse; •  NÃO APLICÁVEIS, reportados como tais com justificativa: os itens que pressupõem medida de efeito, síntese estatística, meta-análise, certeza da evidência por GRADE e risco de viés por instrumentos de ensaio clínico — o objeto é artefato de representação, não intervenção; •  ADAPTADOS ao objeto, com a adaptação explicitada: a caracterização dos artefatos recuperados, a sua comparação por cobertura conceitual, granularidade e grau de formalização, e a síntese narrativa que substitui a síntese quantitativa. |
| :---- |

| Avaliação dos artefatos não é avaliação de risco de viés: documentação, disponibilidade, licença, alinhamento a padrão ou ontologia de topo e evidência de avaliação figuram no protocolo e no relato como QUALIDADE E CONDIÇÕES DE REUTILIZAÇÃO DOS ARTEFATOS. A declaração de não aplicabilidade dos itens de risco de viés do PRISMA fica SEPARADA dessa avaliação. Limite de alcance: a revisão alcança os artefatos indexados nas quatro bases ou citados pelos estudos incluídos; a cobertura NÃO SE APRESENTA COMO EXAUSTIVA, e as lacunas são lacunas na literatura alcançada. Operacionalização no protocolo (`[protocolo] fontes` e `[protocolo] procedimentos`). |
| :---- |
