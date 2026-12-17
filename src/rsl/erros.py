"""Exceções tipadas. Cada uma corresponde a um código de saída; só `__main__` converte.

Nenhum módulo do pacote encerra o processo: a falha sobe como exceção, e o ponto de
entrada imprime a mensagem e termina com o código da exceção.
"""

from .saida import Saida, registra_acao


class ErroRSL(Exception):
    """Falha que encerra o subcomando com um código próprio."""

    codigo = Saida.REPROVADO


class Uso(ErroRSL):
    """Argumento inválido para o subcomando (sigla, expressão, faceta)."""

    codigo = Saida.USO


class ConfiguracaoInvalida(ErroRSL):
    """O config.toml não existe, não é TOML válido, não tem uma chave exigida ou tem chave
    desconhecida, ou uma chave de arquivo do protocolo de busca aponta arquivo inexistente."""

    codigo = Saida.CONFIGURACAO


class ProtocoloInvalido(ErroRSL):
    """O protocolo ou um procedimento de busca não tem a forma que o leitor sabe interpretar.

    `elemento` é a declaração da gramática violada (ver `dominio/esquema.py`); a mensagem leva
    o documento e o nome do elemento, com o mesmo nome que `rsl projeto mostrar --gramatica` exibe.
    """

    codigo = Saida.PROTOCOLO_ILEGIVEL

    def __init__(self, elemento, detalhe, documento=None):
        self.elemento = elemento
        self.detalhe = detalhe
        self.documento = documento or getattr(elemento, "documento", "")
        super().__init__(self._texto())

    def _texto(self):
        nome = getattr(self.elemento, "rotulo", None) or str(self.elemento or "")
        partes = [p for p in (self.documento, nome) if p]
        return f"{' › '.join(partes)}: {self.detalhe}" if partes else str(self.detalhe)


class DadosInvalidos(ErroRSL):
    """Arquivo alimentado, exportação ou arquivo de entrada ausente ou ilegível."""

    codigo = Saida.DADOS


class FonteExterna(ErroRSL):
    """Fonte externa com erro de rede, bloqueio, captcha, limite ou resposta fora do
    formato esperado. Interrompe sem nova tentativa, salvo a subclasse `FonteTransitoria`."""

    codigo = Saida.FONTE_EXTERNA


class FonteTransitoria(FonteExterna):
    """Erro de rede transitório (conexão interrompida ou tempo esgotado). É `FonteExterna`
    para quem não o distingue; só a rede do TemaTres o repete, em número limitado
    (AGENTS.md §9)."""


class Reprovado(ErroRSL):
    """O conteúdo não satisfaz uma condição de aceite e a operação não pode seguir (ex.:
    composição das expressões incoerente para a derivação)."""

    codigo = Saida.REPROVADO

    def __init__(self, mensagem, acao=None):
        if not acao:
            raise ValueError(f"Reprovado exige ação corretiva (`acao`): {mensagem}")
        self.acao = acao
        super().__init__(mensagem)

    def relata(self):
        """Registra a sua ação corretiva no coletor aberto, ao ser relatada."""
        if self.acao:
            registra_acao(self.acao)


class FonteMudou(Reprovado):
    """Arquivo-fonte mudou desde a leitura: o comando não grava, nomeia o arquivo e pede
    nova execução. O erro de programação de gravar alvo nunca lido é `RuntimeError`, e não
    esta exceção."""

    def __init__(self, arquivo):
        self.arquivo = arquivo
        super().__init__(f"{arquivo}: arquivo-fonte mudou desde a leitura; refaça a "
                         f"execução — nada foi gravado",
                         acao=f"conferir a edição de `{arquivo}` e repetir o comando")


class BlocoInvalido(ProtocoloInvalido):
    """O bloco de resultados do `sondagens.toml` de uma base fora da forma: marcador ausente,
    repetido ou fora de ordem, `[[resultados]]` fora do bloco, linha depois do fim. É dado
    gravado por comando, e não fonte editável: sai com DADOS. Herda de ProtocoloInvalido para
    reprovar só aquela base onde a leitura da fonte se isola por base."""

    codigo = Saida.DADOS


class Recusas(ErroRSL):
    """Recusa conjunta de um lote: cada item recusado com a sua mensagem e o seu código; o
    lote sai com o mais grave entre eles, e nada se grava."""

    def __init__(self, cabecalho, recusas):
        from .saida import mais_grave                                 # noqa: PLC0415
        self.recusas = list(recusas)                  # [(item, ErroRSL)]
        self.codigo = mais_grave(*(e.codigo for _, e in self.recusas))
        linhas = [cabecalho] + [f"  - {item}: {e} [{Saida(e.codigo).name}]"
                                for item, e in self.recusas]
        super().__init__("\n".join(linhas))
