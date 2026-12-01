"""Contexto explícito de uma execução: a configuração, o texto do protocolo, dos
procedimentos de busca gerados, da fonte de cada procedimento, do arquivo de sementes, do
arquivo de exceções de flexão e da cópia da coleção do Zotero.

O subcomando cria o contexto e o passa às funções; não há estado de módulo. O autoteste
cria contextos sobre cópias em memória (texto alterado, procedimento de busca alterado, configuração
alterada) sem reimportar nada.
"""

from . import config as _config

# Registros da validação ainda não lidos (None quer dizer "ausente").
_NAO_LIDA = object()


class Contexto:
    def __init__(self, cfg, texto=None, procedimentos=None, sementes=None, fontes=None,
                 flexoes=None, validacao=_NAO_LIDA, zotero=None,
                 avaliacao=_NAO_LIDA, caminho_sementes=None):
        self.config = cfg
        self._texto = texto
        self._procedimentos = dict(procedimentos or {})
        self._sementes = sementes
        self._caminho_sementes = caminho_sementes
        self._fontes = dict(fontes or {})
        self._flexoes = flexoes
        self._validacao = validacao
        self._zotero = zotero
        self._avaliacao = avaliacao
        self._protocolo = None

    @classmethod
    def carrega(cls, caminho_config=None):
        """Contexto da configuração em uso (ConfiguracaoInvalida se ela falhar)."""
        return cls(_config.carrega(caminho_config))

    # ------------------------------------------------------------------- documentos
    @property
    def texto(self):
        """Texto do protocolo: o da cópia em memória, ou o do arquivo configurado."""
        if self._texto is None:
            try:
                self._texto = self.config.protocolo().read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError) as e:
                from .erros import DadosInvalidos                     # noqa: PLC0415
                raise DadosInvalidos(
                    f"{_config.relativo(self.config.protocolo())}: protocolo ilegível ({e})"
                ) from None
        return self._texto

    @property
    def caminho_protocolo(self):
        return self.config.valor("protocolo")

    @property
    def texto_sementes(self):
        """Texto do arquivo de sementes: o da cópia em memória, ou o do arquivo configurado
        (ConfiguracaoInvalida se ausente)."""
        if self._sementes is None:
            self._sementes = self.config.sementes().read_text(encoding="utf-8")
        return self._sementes

    @property
    def caminho_sementes(self):
        """O caminho do arquivo de sementes: o dado com o texto em memória (`--sementes`), ou o
        de `[documentos] sementes`."""
        return self._caminho_sementes or self.config.valor("documentos.sementes")

    def procedimento(self, sigla, caminho):
        """Texto do procedimento de busca gravado de uma base (saída de geração): o da cópia
        em memória, ou o do arquivo; None se não existe."""
        if sigla in self._procedimentos:
            return self._procedimentos[sigla]
        arquivo = _config.RAIZ / caminho
        return arquivo.read_text(encoding="utf-8") if arquivo.exists() else None

    def fonte_bruta(self, sigla, arquivo):
        """A fonte de uma base, sem validar: {"toml": texto ou dict já lido, "pasta_antiga":
        caminho da pasta com o nome da sigla ao lado do arquivo, ou None}, a da cópia em
        memória ou a do disco; None se o arquivo não existe."""
        if sigla in self._fontes:
            return self._fontes[sigla]
        caminho = _config.RAIZ / arquivo
        if not caminho.is_file():
            return None
        antiga = caminho.with_suffix("")
        return {"toml": caminho.read_text(encoding="utf-8"),
                "pasta_antiga": _config.relativo(antiga) if antiga.is_dir() else None}

    @property
    def texto_flexoes(self):
        """Texto do arquivo de exceções de flexão; None se não existe (nenhuma exceção)."""
        if self._flexoes is None:
            arquivo = self.config.caminho("dados.flexoes")
            self._flexoes = arquivo.read_text(encoding="utf-8") if arquivo.exists() else ""
        return self._flexoes

    def _texto_registro(self, chave, atributo, rotulo):
        """Texto de um dos registros da validação; None se o arquivo não existe."""
        if getattr(self, atributo) is _NAO_LIDA:
            from .erros import DadosInvalidos                       # noqa: PLC0415
            arquivo = self.config.caminho(chave)
            try:
                setattr(self, atributo, (arquivo.read_text(encoding="utf-8")
                                         if arquivo.exists() else None))
            except (OSError, UnicodeDecodeError) as e:
                raise DadosInvalidos(f"{_config.relativo(arquivo)}: {rotulo} ilegível "
                                     f"({e})") from None
        return getattr(self, atributo)

    @property
    def texto_avaliacao(self):
        """Texto do arquivo de avaliação (`[documentos] avaliacao`); "" se não existe."""
        if self._avaliacao is _NAO_LIDA:
            arquivo = self.config.caminho("documentos.avaliacao")
            try:
                self._avaliacao = (arquivo.read_text(encoding="utf-8")
                                   if arquivo.exists() else "")
            except (OSError, UnicodeDecodeError) as e:
                from .erros import DadosInvalidos                   # noqa: PLC0415
                raise DadosInvalidos(f"{_config.relativo(arquivo)}: arquivo de avaliação "
                                     f"ilegível ({e})") from None
        return self._avaliacao

    @property
    def caminho_avaliacao(self):
        return self.config.valor("documentos.avaliacao")

    @property
    def texto_validacao(self):
        """Texto do registro da validação terminológica (`[dados] validacao`); None se não
        existe."""
        return self._texto_registro("dados.validacao", "_validacao",
                                    "registro da validação")

    @property
    def zotero(self):
        """A cópia da coleção do Zotero (`[dados] zotero`): a em memória, ou a do arquivo.
        DadosInvalidos se ausente ou ilegível, com a indicação de `sementes sincronizar --gravar`."""
        if self._zotero is None:
            from .zotero import le_copia                            # noqa: PLC0415
            self._zotero = le_copia(self.config.caminho("dados.zotero"))
        return self._zotero

    def protocolo(self):
        """O protocolo lido, uma vez por contexto (ProtocoloInvalido se ilegível)."""
        if self._protocolo is None:
            from .leitura import analisa                            # noqa: PLC0415
            self._protocolo = analisa(self)
        return self._protocolo

    # ---------------------------------------------------------------------- cópias
    def _copia(self, **mudou):
        atual = {"cfg": self.config, "texto": self._texto, "procedimentos": self._procedimentos,
                 "sementes": self._sementes, "fontes": self._fontes,
                 "flexoes": self._flexoes, "validacao": self._validacao,
                 "zotero": self._zotero,
                 "avaliacao": self._avaliacao, "caminho_sementes": self._caminho_sementes}
        atual.update(mudou)
        return Contexto(**atual)

    def com_texto(self, texto):
        return self._copia(texto=texto)

    def com_procedimentos(self, procedimentos):
        return self._copia(procedimentos={**self._procedimentos, **procedimentos})

    def com_fontes(self, fontes):
        """Cópia com a fonte de algumas bases em memória: {sigla: {"toml", "pasta_antiga"}};
        "toml" pode ser o dict já lido."""
        return self._copia(fontes={**self._fontes, **fontes})

    def com_flexoes(self, texto):
        return self._copia(flexoes=texto)

    def com_validacao(self, texto):
        """Cópia com o registro da validação em memória; None: arquivo ausente."""
        return self._copia(validacao=texto)

    def com_sementes(self, texto, caminho=None):
        """Cópia com o texto do arquivo de sementes em memória; `caminho`, quando dado, é o
        que as mensagens nomeiam (o arquivo de `--sementes`)."""
        return self._copia(sementes=texto, caminho_sementes=caminho or self._caminho_sementes)

    def com_zotero(self, doc):
        """Cópia com a cópia da coleção do Zotero em memória (dict já lido)."""
        return self._copia(zotero=doc)

    def com_avaliacao(self, texto):
        """Cópia com o arquivo de avaliação em memória; "" é arquivo ausente."""
        return self._copia(avaliacao=texto)

    def com_config(self, cfg):
        return self._copia(cfg=cfg)
