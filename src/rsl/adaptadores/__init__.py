"""A base pela sigla: pasta, composição, derivado, procedimento e sondagens.

A interface do pacote é `da_base`: um interpretador e N arquivos de dados, com o
`adaptador.toml` de cada base como seam. Fora daqui ficam só as operações que não são de uma
base — `gerar`, `iniciar`, `problemas_igualdade` e `le_exportacao` — e os `cmd_*` que o
`__main__` aponta. Nenhum módulo fora do pacote importa os seus submódulos.
"""

from ..erros import Reprovado
from .capacidades import (capacidades_calculadas, mensagem_sem_lastro, sem_lastro)
from .composicao import (Composicao, flexiona, grupo, grupo_de_dois, interior, literal,
                         vigentes)
from .derivado import MODO_CURADA, MODOS_EXECUCAO, base_derivada, forma_execucao
from .inicio import cmd_iniciar, cria_pasta_atomica, inicia, textos_inicio
from .leitores import (CAMPOS, SEPARADOR_VALORES, TIPOS_RIS, le_arquivo, le_ris,
                       le_tabela, le_wos_txt, ris_de)
from .pasta import (divide_bloco, documento, le_bloco, le_fonte, le_relacao,
                    linhas_da_prosa, marcas_de_referencia, ordem_das_sondagens, pendentes,
                    relacao_verificada, resultado_admitido, resultados_vigentes, selo_de,
                    semente_no_texto, sementes_sem_texto, sementes_true, situacao_calculada,
                    transformacao_com_expressao)
# A geração do procedimento importa `sincronia`, que importa `cobertura`, que importa este
# pacote: o nome é resolvido na primeira leitura, e não na importação, para não fechar o ciclo.
_DO_PROCEDIMENTO = ("cmd_gerar", "composicao_da_base", "gera", "gera_base", "imprime_sondagem",
                    "problemas_igualdade", "roteiro", "roteiro_da_sondagem",
                    "sondagens_que_bloqueiam", "texto_procedimento", "variantes_previstas",
                    "_ensaio_derivacoes", "_ensaio_flexoes")


def __getattr__(nome):
    if nome in _DO_PROCEDIMENTO:
        from . import procedimento                                     # noqa: PLC0415
        return getattr(procedimento, nome)
    raise AttributeError(f"module {__name__!r} has no attribute {nome!r}")

# `le_exportacao`: o leitor escolhe pelo formato do arquivo, não pela base.
le_exportacao = le_arquivo


class Base:
    """A base `sigla` com a fonte lida, a composição e o derivado memoizado.

    `fonte` e `comp` são os da leitura corrente; `derivado` é calculado na primeira leitura
    e memoizado pela chave de conteúdo do contexto. `composicao` reprova a flexão
    indecidível, como a geração do procedimento; `texto`, `roteiro` e `bloqueiam` leem o
    procedimento e as sondagens já compostos.
    """

    def __init__(self, ctx, d, sigla, fonte, comp, derivado=None):
        self.ctx, self.d, self.sigla = ctx, d, sigla
        self.fonte, self.comp = fonte, comp
        self._derivado = derivado

    @property
    def derivado(self):
        if self._derivado is None:
            self._derivado = base_derivada(self.ctx, self.d, self.sigla)
        return self._derivado

    @property
    def composicao(self):
        """A composição, com a flexão indecidível reprovando nomeando a base."""
        if self.comp.indecidiveis:
            raise Reprovado(f"{self.sigla}: flexão indecidível — " + "; ".join(
                f"{e.termo!r} ({e.idioma}): {e.motivo}" for e in self.comp.indecidiveis)
                + f"; declarar a contagem em "
                  f"`{self.ctx.config.valor('protocolo.termos')}`")
        return self.comp

    @property
    def forma_execucao(self):
        """A forma de execução declarada na fonte (`[execucao] forma`)."""
        return self.fonte["dado"]["execucao"]["forma"]

    @property
    def texto(self):
        """O procedimento de busca inteiro, como texto, nas sete seções da gramática."""
        return texto_procedimento(self.ctx, self.d, self.fonte, self.comp)

    def roteiro(self, sd, com_resultado=False):
        """Linhas do roteiro completo da sondagem `sd`."""
        return roteiro_da_sondagem(self.fonte, self.comp, sd, com_resultado=com_resultado)

    def bloqueiam(self):
        """{SDn: [capacidade]} das sondagens sem resultado que sustentam capacidade usada."""
        return sondagens_que_bloqueiam(self.fonte, self.comp)


def da_base(ctx, d, sigla, flexao=True, lastro=True):
    """A base `sigla`: fonte, composição, derivado memoizado, roteiro e sondagens.

    Com `lastro` (o padrão), a composição vem do derivado memoizado, e a capacidade usada
    sem lastro reprova a base; sem ele, a composição é a corrente, sem memo, e as faltas
    ficam em `sem_lastro`, para o roteiro e o registro de uma base ainda bloqueada.
    """
    classe = getattr(ctx, "composicao", None)
    if lastro:
        base = base_derivada(ctx, d, sigla, flexao=flexao)
        return Base(ctx, d, sigla, base["fonte"], base["comp"], base)
    fonte = le_fonte(ctx, d, sigla)
    comp = (classe or Composicao)(ctx, d, fonte, flexao=flexao, lastro=False)
    return Base(ctx, d, sigla, fonte, comp)
