"""Exceções tipadas. Cada uma corresponde a um código de saída; só `__main__` converte.

Nenhum módulo do pacote encerra o processo: a falha sobe como exceção, e o ponto de
entrada imprime a mensagem e termina com o código da exceção.
"""

import re

from .saida import Saida, registra_acao

CMD = "python3 -m rsl"
_ARQUIVO = re.compile(r"[^\s:`'\"()\[\]]+\.(?:toml|env|ris|bib|nbib|csv|json|md|txt)")


def _arquivo_da_mensagem(texto):
    """O primeiro nome de arquivo reconhecível na mensagem, ou None."""
    m = _ARQUIVO.search(str(texto))
    return m.group(0) if m else None


class ErroRSL(Exception):
    """Falha que encerra o subcomando com um código próprio."""

    codigo = Saida.REPROVADO

    def acao_corretiva(self, comando=None):
        """A ação corretiva da exceção; vazia quando não há (a base usa `self.acao`)."""
        texto = getattr(self, "acao", "") or ""
        return texto

    def relata(self, comando=None):
        """Registra a ação corretiva no coletor aberto, ao ser relatada."""
        texto = self.acao_corretiva(comando)
        if not texto:
            return
        if isinstance(texto, str):
            registra_acao(texto)
        else:
            registra_acao(*texto)


class Uso(ErroRSL):
    """Argumento inválido para o subcomando (sigla, expressão, faceta)."""

    codigo = Saida.USO

    def acao_corretiva(self, comando=None):
        caminho = getattr(comando, "caminho", None)
        alvo = f"`{CMD} {caminho} -h`" if caminho else f"`{CMD} <componente> <ação> -h`"
        return f"consultar a ajuda do comando com {alvo} e corrigir os argumentos"


class ConfiguracaoInvalida(ErroRSL):
    """O config.toml não existe, não é TOML válido, não tem uma chave exigida ou tem chave
    desconhecida, ou uma chave de arquivo do protocolo de busca aponta arquivo inexistente."""

    codigo = Saida.CONFIGURACAO

    def acao_corretiva(self, comando=None):
        texto = str(self)
        arquivo = _arquivo_da_mensagem(texto) or "config.toml"
        detalhe = texto
        for prefixo in (f"{arquivo}: ", f"{arquivo} "):
            if detalhe.startswith(prefixo):
                detalhe = detalhe[len(prefixo):].strip()
                break
        return (f"corrigir `{arquivo}` no ponto indicado ({detalhe}) e repetir o comando")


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

    def acao_corretiva(self, comando=None):
        documento = self.documento or "documento do protocolo"
        nome = getattr(self.elemento, "rotulo", None) or str(self.elemento or "")
        secao = f", seção `{nome}`" if nome else ""
        return f"corrigir `{documento}`{secao} no ponto indicado e repetir o comando"


class DadosInvalidos(ErroRSL):
    """Arquivo alimentado, exportação ou arquivo de entrada ausente ou ilegível."""

    codigo = Saida.DADOS

    def acao_corretiva(self, comando=None):
        texto = str(self)
        arquivo = _arquivo_da_mensagem(texto)
        alvo = f"`{arquivo}`" if arquivo else "o arquivo nomeado na mensagem"
        m = re.search(r"python3\s+-m\s+rsl[^;.\n]*", texto)
        produtor = f" ({m.group(0).strip()})" if m else ""
        return (f"conferir {alvo} e o comando que o produz{produtor}, conforme a mensagem, "
                f"e repetir o comando")


class FonteExterna(ErroRSL):
    """Fonte externa com erro de rede, bloqueio, captcha, limite ou resposta fora do
    formato esperado. Interrompe sem nova tentativa, salvo a subclasse `FonteTransitoria`."""

    codigo = Saida.FONTE_EXTERNA

    def acao_corretiva(self, comando=None):
        copia = False
        if comando is not None:
            from . import tabela_de_comandos as T                    # noqa: PLC0415
            copia = bool(getattr(comando, "contexto", False)
                         and (getattr(comando, "componente", None),
                              getattr(comando, "verbo", None)) not in T.SEM_COPIA)
        alvo = "abrir o Zotero com o acesso local"
        if copia:
            alvo += " ou repetir com `--copia`"
        return (f"a mensagem nomeia a fonte; com o Zotero, {alvo}, nunca repetir "
                f"automaticamente; a execução é do pesquisador")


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

    def acao_corretiva(self, comando=None):
        documento = self.documento or "sondagens.toml"
        return (f"conferir o comando que gravou `{documento}` (o bloco não se edita à mão) "
                f"e repetir o comando")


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

    def acao_corretiva(self, comando=None):
        acoes = []
        for _, e in self.recusas:
            a = e.acao_corretiva(comando) if isinstance(e, ErroRSL) else ""
            if a:
                acoes.extend([a] if isinstance(a, str) else a)
        return list(dict.fromkeys(acoes))
