## ADDED Requirements

### Requirement: Exclusão no casamento local
Com a STR de exclusão presente, a avaliação local de toda expressão (derivação, fidelidade, calibração, análise da
sensibilidade e simulação da executada) SHALL negar o registro que casa algum termo do
grupo de exclusão da base. O casamento do grupo de exclusão SHALL seguir as regras do casamento
das facetas (requisitos "Casamento local pelos termos da base" e "Casamento local respeita a
fronteira entre trechos"), nos campos da negação declarada. O relato da recuperação das
sementes SHALL apontar, como indício, a semente não recuperada cujo título, resumo ou
palavras-chave casam termo da STRX, com o termo casado.

#### Scenario: EB1 derivada com exclusão
- **WHEN** um registro da exportação da EB4 casa as quatro facetas e traz `child rearing` no
  resumo, e a STRX contém `"child rearing"`
- **THEN** o registro não entra na EB1 derivada localmente

#### Scenario: Semente negada pela exclusão
- **WHEN** a semente SE3 não está na exportação da EB4, e o seu título traz `child rearing`,
  termo da STRX
- **THEN** a recuperação das sementes relata SE3 como indício de perda pela exclusão, com o
  termo casado, sem alterar a contagem

#### Scenario: Sem termo excluído
- **WHEN** não há STRX
- **THEN** o casamento local e a recuperação das sementes dão o mesmo resultado de antes desta
  capacidade
