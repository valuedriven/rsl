"""Contexto explícito de uma execução: a configuração, o texto do protocolo, dos
procedimentos de busca gerados, da pasta de cada base (a fonte do procedimento), do arquivo de
sementes, do arquivo de exceções de flexão e das sementes do Zotero — a coleção viva por
padrão, ou o instantâneo de `[temporarios] zotero` com `copia`.

O subcomando cria o contexto e o passa às funções; não há estado de módulo. O autoteste
cria contextos sobre cópias em memória (texto alterado, procedimento de busca alterado, configuração
alterada) sem reimportar nada.
"""

from . import config as _config
from . import arquivos
from . import cache
from .erros import FonteMudou
from .integracoes import Integracoes
from .integracoes.zotero import biblioteca as ZB
from .integracoes.zotero.copia import CMD_COPIAR, le_copia, via_da_copia
from .memo import Memo
from . import adaptadores as A

# Registros da validação ainda não lidos (None quer dizer "ausente").
_NAO_LIDA = object()


class Contexto:
    # Padrão da opção `copia`. Produção lê o Zotero vivo; o autoteste o troca para ler o
    # instantâneo em cópias criadas sem opção explícita (a leitura viva dos cenários é pedida
    # com `copia=False` e o cliente simulado).
    copia_padrao = False
    # Como se constrói `integracoes`: `Integracoes(config, **adapters)`. O autoteste troca por
    # uma fábrica que completa os adapters ausentes com os em memória, que recusam a rede real.
    integracoes_padrao = None

    def __init__(self, cfg, procedimentos=None, sementes=None, fontes=None,
                 termos=None, zotero=None,
                 avaliacao=_NAO_LIDA, caminho_sementes=None, memo=None, arquivos=None,
                 relato=_NAO_LIDA, modelo=_NAO_LIDA, copia=None, saida=None, adapters=None,
                 composicao=None, lidos=None, destino=None, modelo_em_memoria=False,
                 relato_plano=_NAO_LIDA, modelo_plano=_NAO_LIDA, arquivos_do_plano=None,
                 modelo_plano_em_memoria=False, fontes_do_plano_em_memoria=False):
        self.config = cfg
        # `copia`: lê o instantâneo de `[temporarios] zotero` em vez da coleção viva.
        # `saida`: destino do relato de origem (o stderr quando o comando emite --json).
        self.copia = bool(self.copia_padrao if copia is None else copia)
        self._saida = saida or print
        self._origem_dita = False
        self._cache_estado = ""
        # Memo das primitivas puras, compartilhado pelas cópias do mesmo comando e
        # descartado com o contexto. A chave de cada entrada deriva do conteúdo.
        self.memo = memo if memo is not None else Memo()
        self._arquivos = dict(arquivos) if arquivos is not None else None
        self._procedimentos = dict(procedimentos or {})
        self._sementes = sementes
        self._caminho_sementes = caminho_sementes
        self._fontes = dict(fontes or {})
        self._termos = termos
        self._zotero = zotero
        self._avaliacao = avaliacao
        self._protocolo = None
        self._relato = relato
        self._modelo = modelo
        self._modelo_em_memoria = modelo_em_memoria
        self._arquivos_do_plano = (dict(arquivos_do_plano)
                                    if arquivos_do_plano is not None else None)
        self._relato_plano = relato_plano
        self._modelo_plano = modelo_plano
        self._modelo_plano_em_memoria = modelo_plano_em_memoria
        self._fontes_do_plano_em_memoria = fontes_do_plano_em_memoria
        self._adapters = dict(adapters or {})
        # Classe compositora da base; `None` deixa o padrão de `adaptadores.da_base`.
        self.composicao = composicao
        # O texto que a execução leu de cada alvo-fonte (design da change 12, D2): a base de
        # comparação da conferência de `grava`, e não o texto corrente. `destino` é o adapter
        # do destino: `None` (o disco) ou o dict em memória de `com_destino_em_memoria`.
        # `_lidos` é o registro das leituras da cadeia: compartilhado por referência como
        # `_destino`, para uma gravação feita por qualquer cópia (o memo do registro das
        # execuções, por exemplo) valer para as demais — a cópia por valor faria cada cópia
        # conferir contra uma leitura defasada e recusar a gravação com FonteMudou. As
        # fronteiras de execução entregam o dict vazio novo (`com_config`, `com_validacao`).
        self._lidos = lidos if lidos is not None else {}
        self._destino = destino

    @classmethod
    def carrega(cls, caminho_config=None, copia=None, saida=None):
        """Contexto da configuração em uso (ConfiguracaoInvalida se ela falhar)."""
        return cls(_config.carrega(caminho_config), copia=copia, saida=saida)

    # ------------------------------------------------------------------- documentos
    @property
    def arquivos_do_protocolo(self):
        """Os textos dos dez arquivos do protocolo, `{chave: texto}`: o da cópia em
        memória (`com_arquivo`), ou o do arquivo configurado."""
        if self._arquivos is None:
            self._arquivos = {}
        caminhos = self.config.arquivos_do_protocolo()
        for chave, caminho in caminhos.items():
            if chave in self._arquivos:
                continue
            try:
                self._arquivos[chave] = caminho.read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError) as e:
                from .erros import DadosInvalidos                     # noqa: PLC0415
                raise DadosInvalidos(
                    f"{self.config.relativo(caminho)}: arquivo de `[protocolo] {chave}` "
                    f"ilegível ({e})") from None
        for chave in caminhos:
            self._lidos.setdefault(("protocolo", chave), self._arquivos[chave])
        return self._arquivos

    @property
    def texto_relato(self):
        """Texto do protocolo de busca legível (`[relato] protocolo`): o da cópia em memória
        (`com_relato`) ou o do arquivo; None se o arquivo não existe. É saída: nenhum valor se
        lê dele, só se confere se ainda é o que a geração produz."""
        if self._relato is _NAO_LIDA:
            caminho = self.config.caminho("relato.protocolo")
            try:
                self._relato = caminho.read_text(encoding="utf-8")
            except FileNotFoundError:
                self._relato = None
            except (OSError, UnicodeDecodeError) as e:
                from .erros import DadosInvalidos                     # noqa: PLC0415
                raise DadosInvalidos(f"{self.config.relativo(caminho)}: arquivo de `[relato] "
                                     f"protocolo` ilegível ({e})") from None
        return self._relato

    @property
    def texto_modelo_protocolo(self):
        """Texto do modelo do protocolo (`[gestao] modelo_protocolo`): o da cópia em memória
        (`com_modelo_protocolo`) ou o do arquivo; None se o arquivo não existe."""
        if self._modelo is _NAO_LIDA:
            caminho = self.config.caminho("gestao.modelo_protocolo")
            try:
                self._modelo = caminho.read_text(encoding="utf-8")
            except FileNotFoundError:
                self._modelo = None
            except (OSError, UnicodeDecodeError) as e:
                from .erros import DadosInvalidos                     # noqa: PLC0415
                raise DadosInvalidos(f"{self.config.relativo(caminho)}: arquivo de "
                                     f"`[gestao] modelo_protocolo` ilegível ({e})") from None
        return self._modelo

    @property
    def arquivos_do_plano(self):
        """Os textos dos arquivos de `[gestao.plano]`, `{chave: texto}`: o da cópia em
        memória (`com_arquivo_do_plano`), ou o do arquivo configurado."""
        if self._arquivos_do_plano is None:
            self._arquivos_do_plano = {}
        for completa in _config.folhas("gestao.plano"):
            chave = completa.rsplit(".", 1)[1]
            if chave in self._arquivos_do_plano:
                continue
            caminho = self.config.caminho(completa)
            try:
                self._arquivos_do_plano[chave] = caminho.read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError) as e:
                from .erros import DadosInvalidos                     # noqa: PLC0415
                raise DadosInvalidos(
                    f"{self.config.relativo(caminho)}: arquivo de `{_config.rotulo(completa)}` "
                    f"ilegível ({e})") from None
        for completa in _config.folhas("gestao.plano"):
            chave = completa.rsplit(".", 1)[1]
            self._lidos.setdefault(("gestao.plano", chave), self._arquivos_do_plano[chave])
        return self._arquivos_do_plano

    @property
    def texto_relato_plano(self):
        """Texto do plano legível (`[relato] plano`): o da cópia em memória
        (`com_relato_plano`) ou o do arquivo; None se o arquivo não existe. É saída: nenhum
        valor se lê dele, só se confere se ainda é o que a geração produz."""
        if self._relato_plano is _NAO_LIDA:
            caminho = self.config.caminho("relato.plano")
            try:
                self._relato_plano = caminho.read_text(encoding="utf-8")
            except FileNotFoundError:
                self._relato_plano = None
            except (OSError, UnicodeDecodeError) as e:
                from .erros import DadosInvalidos                     # noqa: PLC0415
                raise DadosInvalidos(f"{self.config.relativo(caminho)}: arquivo de `[relato] "
                                     f"plano` ilegível ({e})") from None
        return self._relato_plano

    @property
    def texto_modelo_plano(self):
        """Texto do modelo do plano (`[gestao] modelo_plano`): o da cópia em memória
        (`com_modelo_plano`) ou o do arquivo; None se o arquivo não existe."""
        if self._modelo_plano is _NAO_LIDA:
            caminho = self.config.caminho("gestao.modelo_plano")
            try:
                self._modelo_plano = caminho.read_text(encoding="utf-8")
            except FileNotFoundError:
                self._modelo_plano = None
            except (OSError, UnicodeDecodeError) as e:
                from .erros import DadosInvalidos                     # noqa: PLC0415
                raise DadosInvalidos(f"{self.config.relativo(caminho)}: arquivo de "
                                     f"`[gestao] modelo_plano` ilegível ({e})") from None
        return self._modelo_plano

    @property
    def caminhos_do_protocolo(self):
        """Os caminhos dos dez arquivos, como estão no `config.toml`, `{chave: caminho}`."""
        return {c: self.config.valor(f"protocolo.{c}") for c in _config.CHAVES_DO_PROTOCOLO}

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
        de `[protocolo] sementes`."""
        return self._caminho_sementes or self.config.valor("protocolo.sementes")

    def procedimento(self, sigla, caminho):
        """Texto do procedimento de busca gravado de uma base (saída de geração): o da cópia
        em memória, ou o do arquivo; None se não existe."""
        if sigla in self._procedimentos:
            return self._procedimentos[sigla]
        arquivo = self.config.raiz / caminho
        return arquivo.read_text(encoding="utf-8") if arquivo.exists() else None

    def grava_procedimento(self, sigla, caminho, texto):
        """Grava o procedimento de busca de uma base (saída de geração) e devolve o texto
        relido. Com destino em memória (`com_destino_em_memoria`), grava no dict, sob
        `("procedimento", sigla)`, e na cópia em memória que `procedimento` lê: nada vai ao
        disco, como na gravação das fontes."""
        if self._destino is not None:
            self._destino[("procedimento", sigla)] = texto
            self._procedimentos[sigla] = texto
            return self.procedimento(sigla, caminho)
        arquivo = self.config.raiz / caminho
        arquivo.parent.mkdir(parents=True, exist_ok=True)
        arquivos.grava(arquivo, texto)
        return arquivo.read_text(encoding="utf-8")

    def fonte_bruta(self, sigla, pasta):
        """A pasta de uma base, sem validar: {"arquivos": {papel: texto, dict já lido ou None
        quando o arquivo não existe}, "estranhos": [caminhos de arquivo ou subpasta fora dos
        nomes fixos]}, a da cópia em memória ou a do disco; None se a pasta não existe. Os
        papéis são os arquivos editáveis da gramática e o registro das execuções.

        Na cópia em memória, `execucoes` é o registro da cópia (texto, dict já lido, ou None para
        o arquivo ausente); a chave que falta é arquivo ausente, como a dos demais papéis."""
        caminho = self.config.raiz / pasta
        if sigla in self._fontes:
            fonte = self._fontes[sigla]
            self._lidos.update({("fonte", sigla, papel): v
                                for papel, v in fonte["arquivos"].items()
                                if ("fonte", sigla, papel) not in self._lidos
                                and (v is None or isinstance(v, str))})
            return fonte
        if not caminho.is_dir():
            return None
        arquivos = {}
        for papel in (*A.ARQUIVOS_EDITAVEIS, *A.ARQUIVOS_OPCIONAIS):
            arq = caminho / A.arquivo(papel)
            arquivos[papel] = arq.read_text(encoding="utf-8") if arq.is_file() else None
        estranhos = sorted(self.config.relativo(x) + ("/" if x.is_dir() else "")
                           for x in caminho.iterdir() if x.name not in A.NOMES_DA_PASTA
                           or not x.is_file())
        for papel, texto in arquivos.items():
            self._lidos.setdefault(("fonte", sigla, papel), texto)
        return {"arquivos": arquivos, "estranhos": estranhos}

    @property
    def texto_termos(self):
        """Texto do arquivo de termos (`[protocolo] termos`); "" se não existe (nenhuma
        decisão nem contagem)."""
        if self._termos is None:
            arquivo = self.config.caminho("protocolo.termos")
            try:
                self._termos = arquivo.read_text(encoding="utf-8") if arquivo.exists() else ""
            except (OSError, UnicodeDecodeError) as e:
                from .erros import DadosInvalidos                       # noqa: PLC0415
                raise DadosInvalidos(f"{self.config.relativo(arquivo)}: arquivo de termos "
                                     f"ilegível ({e})") from None
        self._lidos.setdefault("termos", self._termos)
        return self._termos

    @property
    def texto_avaliacao(self):
        """Texto do arquivo de avaliação (`[gestao] avaliacao`); "" se não existe."""
        if self._avaliacao is _NAO_LIDA:
            arquivo = self.config.caminho("gestao.avaliacao")
            try:
                self._avaliacao = (arquivo.read_text(encoding="utf-8")
                                   if arquivo.exists() else "")
            except (OSError, UnicodeDecodeError) as e:
                from .erros import DadosInvalidos                   # noqa: PLC0415
                raise DadosInvalidos(f"{self.config.relativo(arquivo)}: arquivo de avaliação "
                                     f"ilegível ({e})") from None
        return self._avaliacao

    @property
    def caminho_avaliacao(self):
        return self.config.valor("gestao.avaliacao")

    @property
    def texto_validacao(self):
        """O texto do arquivo de termos (`termos.registro.Textos`); None quando ele não
        existe."""
        from .termos.registro import Textos                             # noqa: PLC0415
        # `texto_termos` registra o alvo `termos` como lido mesmo quando o arquivo não existe
        # ("" é arquivo ausente); sem isso, um `grava_varios` de "termos" recusaria o alvo como
        # nunca lido (RuntimeError) no projeto sem o arquivo. `or None` preserva o
        # None=arquivo ausente.
        termos = self.texto_termos or None
        return None if termos is None else Textos(termos)

    @property
    def caminhos_termos(self):
        """O caminho do arquivo de termos (`termos.registro.Caminhos`)."""
        from .termos.registro import Caminhos                           # noqa: PLC0415
        return Caminhos(self.config.caminho("protocolo.termos"))

    @property
    def zotero(self):
        """As sementes: no modo cache, o instantâneo de `[temporarios] zotero`, conferido e
        renovado pela coleção viva; fora dele, a coleção viva do Zotero, pela via de
        `[zotero] acesso`, por padrão, ou o instantâneo com `copia`.

        A coleção em memória (`com_zotero`) é devolvida como está, sem acesso e sem relato.
        No modo cache, a cópia atual é usada e a verificação vai ao marcador; a obsoleta ou
        ausente é renovada pela etapa de cópia de `sementes sincronizar`; sem resposta do
        Zotero, a presente é usada e relatada não verificada, e a ausente sai com DADOS. A
        leitura viva confere o par biblioteca/coleção e falha com FONTE_EXTERNA, sem cair no
        instantâneo. O instantâneo ausente ou ilegível, com `copia`, é DADOS, e o de outra
        biblioteca ou coleção também, nomeando as duas. A origem é relatada uma vez por
        contexto.
        """
        if self._zotero is None:
            if cache.modo(self.config):
                self._zotero = self._zotero_do_cache()
            else:
                self._zotero = (self._zotero_do_instantaneo() if self.copia
                                else self._zotero_vivo())
            self._diz_origem()
        return self._zotero

    def _zotero_do_cache(self):
        """O instantâneo no modo cache: parte dele, confere com o Zotero e o renova pela
        etapa de cópia quando obsoleto ou ausente. Sem resposta do Zotero, usa o presente e o
        relata não verificado; ausente, sai com DADOS nomeando `sementes sincronizar
        --gravar`. O instantâneo de outra biblioteca ou coleção é renovado como obsoleto."""
        import datetime                                                # noqa: PLC0415
        from .busca.copias import ATUAL, OBSOLETA, Conferencia, confere_copia  # noqa: PLC0415
        from .erros import DadosInvalidos, FonteExterna                 # noqa: PLC0415
        from .integracoes.zotero.copia import (copia as copia_da_colecao,  # noqa: PLC0415
                                               le_marcador, regrava_verificacao)
        caminho = cache.caminho_das_sementes(self.config)
        biblioteca = self.config.biblioteca()
        colecao = self.config.valor("zotero.seeds_collection")
        marca, motivo = le_marcador(caminho)
        presente = le_copia(caminho) if caminho.exists() else None
        cli = self.integracoes.zotero()
        if presente is None:
            conf = Conferencia(OBSOLETA, "cópia ausente")
        else:
            conf = confere_copia(caminho, marca, cli, biblioteca, colecao, motivo=motivo)
        if conf.estado == ATUAL:
            agora = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
            regrava_verificacao(caminho, verificada_em=agora, nao_verificada=False)
            self._cache_estado = f"conferida com o Zotero em {agora}; sem mudança"
            return presente
        if conf.estado == OBSOLETA:
            try:
                nova = copia_da_colecao(self, cli)
            except FonteExterna:
                if presente is None:
                    raise DadosInvalidos(
                        f"cópia da coleção do Zotero {self.config.relativo(caminho)} "
                        f"ausente no cache — gravá-la com  {CMD_COPIAR}") from None
                raise
            self._cache_estado = f"renovada ({conf.motivo})"
            return nova
        regrava_verificacao(caminho, nao_verificada=True)
        quando = (marca or {}).get("verificada_em") or (marca or {}).get("lida_em")
        self._cache_estado = ("não verificada (" + conf.motivo + ")"
                              + (f"; última verificação em {quando}" if quando else ""))
        return presente

    def _zotero_do_instantaneo(self):
        from .erros import DadosInvalidos                          # noqa: PLC0415
        doc = le_copia(cache.caminho_das_sementes(self.config))
        biblioteca = self.config.biblioteca()
        colecao = self.config.valor("zotero.seeds_collection")
        if (doc["biblioteca"], doc["colecao"]) != (biblioteca, colecao):
            raise DadosInvalidos(
                f"o instantâneo de `[temporarios] zotero` é de {doc['colecao']} em "
                f"{doc['biblioteca']}, e [zotero] aponta {colecao} em {biblioteca} — regravá-lo "
                f"com  {CMD_COPIAR}")
        return doc

    def _zotero_vivo(self):
        from .erros import FonteExterna                            # noqa: PLC0415
        biblioteca = self.config.biblioteca()
        colecao = self.config.valor("zotero.seeds_collection")
        cli = self.integracoes.zotero()
        try:
            ZB.confere_colecao(cli, biblioteca, colecao)
            return ZB.le_colecao(cli, biblioteca, colecao)
        except FonteExterna as e:
            raise FonteExterna(f"{e} — sementes: coleção {colecao} de {biblioteca}, via "
                               f"{cli.via}") from None

    def _diz_origem(self):
        """Relata a origem das sementes uma vez por contexto, sem repetir na reutilização."""
        if self._origem_dita or self._zotero is None:
            return
        self._origem_dita = True
        doc = self._zotero
        if cache.modo(self.config):
            estado = self._cache_estado or "sem conferência"
            self._saida(f"Sementes: instantâneo de {doc['colecao']} em {doc['biblioteca']}, "
                        f"lido em {doc['lida_em']} (via {via_da_copia(doc)}); {estado}")
        elif self.copia:
            self._saida(f"Sementes: instantâneo de {doc['colecao']} em {doc['biblioteca']}, "
                        f"lido em {doc['lida_em']} (via {via_da_copia(doc)}); sem "
                        f"conferência")
        else:
            self._saida(f"Sementes: coleção {doc['colecao']} de {doc['biblioteca']}, versão "
                        f"{doc['versao']}, lida em {doc['lida_em']} (via "
                        f"{doc.get('via') or 'web'})")

    @property
    def integracoes(self):
        """As fontes externas: o Zotero, os metadados (OpenAlex e Crossref) e o TemaTres, pelos
        adapters entregues (`com_integracoes`) ou, na falta, pelos de rede da configuração."""
        return (self.integracoes_padrao or Integracoes)(self.config, **self._adapters)

    def protocolo(self):
        """O protocolo lido, uma vez por contexto (ProtocoloInvalido se ilegível)."""
        if self._protocolo is None:
            from .dominio import carrega                            # noqa: PLC0415
            self._protocolo = carrega(self)
        return self._protocolo

    # ---------------------------------------------------------------------- escrita
    # Alvos de arquivo-fonte (design D1): o mesmo nome que a leitura usa. `("protocolo",
    # chave)` e `("fonte", sigla, papel)` são tuplas; `"termos"` é a string do arquivo de
    # termos.
    def _resolve(self, alvo):
        """O caminho do arquivo do alvo, resolvido pela configuração."""
        if isinstance(alvo, tuple):
            if alvo[0] == "protocolo" and len(alvo) == 2:
                return self.config.caminho(f"protocolo.{alvo[1]}")
            if alvo[0] == "fonte" and len(alvo) == 3:
                _, sigla, papel = alvo
                return self.config.raiz / self.config.arquivo_da_base(sigla, papel)
        elif alvo == "termos":
            return self.config.caminho("protocolo.termos")
        raise RuntimeError(f"alvo de escrita desconhecido: {alvo!r}")

    @staticmethod
    def _quinbras(texto):
        """O texto sem a diferença de quebra de linha: CRLF e CR solitário viram LF, e o
        arquivo ausente (None) conta como texto vazio."""
        return "" if texto is None else texto.replace("\r\n", "\n").replace("\r", "\n")

    @staticmethod
    def _com_crlf(texto, corrente):
        """`texto` pronto para o destino: sem quebra solta (só LF) e com o CRLF que o
        arquivo original tinha — o texto novo nasce do lido, que já vem sem CRLF."""
        conteudo = Contexto._quinbras(texto)
        if corrente is not None and "\r\n" in corrente:
            conteudo = conteudo.replace("\n", "\r\n")
        return conteudo

    def _texto_corrente(self, alvo):
        """O texto do destino do alvo hoje, como uma releitura o acharia; None: ausente."""
        if self._destino is not None:
            return self._destino.get(alvo)
        caminho = self._resolve(alvo)
        try:
            with open(caminho, encoding="utf-8", newline="") as fh:
                return fh.read()
        except FileNotFoundError:
            return None
        except (OSError, UnicodeDecodeError) as e:
            from .erros import DadosInvalidos                         # noqa: PLC0415
            raise DadosInvalidos(f"{self.config.relativo(caminho)}: arquivo-fonte ilegível "
                                 f"na conferência da gravação ({e})") from None

    @staticmethod
    def _mesmo_texto(lido, corrente):
        """O destino ainda tem o que a execução leu (sem a diferença de quebra de linha)."""
        return Contexto._quinbras(corrente) == Contexto._quinbras(lido)

    def _confere(self, alvo):
        """Confere o alvo antes de gravar: lido pela execução e igual ao do destino (sem a
        diferença de quebra de linha); devolve o texto corrente do destino. Alvo nunca lido
        é erro de programação (`RuntimeError`); texto diferente é a recusa `FonteMudou`."""
        lido = self._lidos.get(alvo, _NAO_LIDA)
        if lido is _NAO_LIDA:
            raise RuntimeError(f"alvo de escrita nunca lido pela execução: {alvo!r}")
        corrente = self._texto_corrente(alvo)
        if not self._mesmo_texto(lido, corrente):
            raise FonteMudou(self.config.relativo(self._resolve(alvo)))
        return corrente

    def _grava_um(self, alvo, texto, corrente):
        """Grava `texto` no destino do alvo, preservando o CRLF que o arquivo tinha."""
        conteudo = self._com_crlf(texto, corrente)
        if self._destino is not None:
            self._destino[alvo] = conteudo
        else:
            arquivos.grava(self._resolve(alvo), conteudo)

    def grava(self, alvo, texto):
        """Grava o arquivo-fonte `alvo` com `texto`, recusando com `FonteMudou` (REPROVADO)
        se o arquivo mudou desde a leitura. Depois, a execução lê o texto gravado: uma
        segunda gravação do mesmo alvo não é recusada pela primeira."""
        corrente = self._confere(alvo)
        self._grava_um(alvo, texto, corrente)
        self._lidos[alvo] = texto

    def grava_varios(self, textos):
        """Grava os arquivos-fonte de `{alvo: texto}` tudo ou nada: confere todos antes do
        primeiro e, se a gravação de um falha no meio, os já gravados voltam ao conteúdo
        anterior (por `arquivos.grava_varios`). Cada alvo recusado levanta `FonteMudou`."""
        itens = list(textos.items()) if isinstance(textos, dict) else list(textos)
        correntes = [(alvo, self._confere(alvo)) for alvo, _ in itens]
        if self._destino is None:
            grava_disco = [(self._resolve(alvo), self._com_crlf(texto, corrente))
                           for (alvo, texto), corrente in zip(itens, correntes)]
            arquivos.grava_varios(grava_disco)
        else:
            for (alvo, texto), corrente in zip(itens, correntes):
                self._destino[alvo] = self._com_crlf(texto, corrente)
        for alvo, texto in itens:
            self._lidos[alvo] = texto

    # ---------------------------------------------------------------------- cópias
    def _copia(self, **mudou):
        atual = {"cfg": self.config, "arquivos": self._arquivos, "procedimentos": self._procedimentos,
                 "sementes": self._sementes, "fontes": self._fontes,
                 "termos": self._termos,
                 "zotero": self._zotero,
                 "avaliacao": self._avaliacao, "caminho_sementes": self._caminho_sementes,
                 "memo": self.memo, "relato": self._relato, "modelo": self._modelo,
                 "modelo_em_memoria": self._modelo_em_memoria,
                 "relato_plano": self._relato_plano, "modelo_plano": self._modelo_plano,
                 "arquivos_do_plano": self._arquivos_do_plano,
                 "modelo_plano_em_memoria": self._modelo_plano_em_memoria,
                 "fontes_do_plano_em_memoria": self._fontes_do_plano_em_memoria,
                 "copia": self.copia, "saida": self._saida, "adapters": self._adapters,
                 "composicao": self.composicao, "lidos": self._lidos,
                 "destino": self._destino}
        atual.update(mudou)
        return Contexto(**atual)


    def com_arquivo(self, chave, texto):
        """Cópia com o texto do arquivo de `[protocolo] <chave>` em memória."""
        return self._copia(arquivos={**self.arquivos_do_protocolo, chave: texto})

    def com_relato(self, texto):
        """Cópia com o protocolo legível em memória; None: arquivo ausente."""
        return self._copia(relato=texto)

    def com_modelo_protocolo(self, texto):
        """Cópia com o modelo do protocolo em memória; None: arquivo ausente."""
        return self._copia(modelo=texto, modelo_em_memoria=True)

    @property
    def modelo_em_memoria(self):
        """O modelo do protocolo foi injetado em memória (`com_modelo_protocolo`), e não é o
        arquivo configurado."""
        return self._modelo_em_memoria

    def com_arquivos_do_plano(self, textos):
        """Cópia com todos os textos de `[gestao.plano]` em memória (`{chave: texto}`)."""
        return self._copia(arquivos_do_plano=dict(textos), fontes_do_plano_em_memoria=True)

    def com_arquivo_do_plano(self, chave, texto):
        """Cópia com o texto do arquivo de `[gestao.plano] <chave>` em memória."""
        return self.com_arquivos_do_plano({**self.arquivos_do_plano, chave: texto})

    def com_relato_plano(self, texto):
        """Cópia com o plano legível em memória; None: arquivo ausente."""
        return self._copia(relato_plano=texto)

    def com_modelo_plano(self, texto):
        """Cópia com o modelo do plano em memória; None: arquivo ausente."""
        return self._copia(modelo_plano=texto, modelo_plano_em_memoria=True)

    @property
    def modelo_plano_em_memoria(self):
        """O modelo do plano foi injetado em memória (`com_modelo_plano`), e não é o arquivo
        configurado."""
        return self._modelo_plano_em_memoria

    @property
    def fontes_do_plano_em_memoria(self):
        """Algum texto de `[gestao.plano]` foi injetado em memória
        (`com_arquivo_do_plano`/`com_arquivos_do_plano`), e não é o arquivo configurado."""
        return self._fontes_do_plano_em_memoria

    def com_procedimentos(self, procedimentos):
        return self._copia(procedimentos={**self._procedimentos, **procedimentos})

    def com_fontes(self, fontes):
        """Cópia com a pasta de algumas bases em memória: {sigla: {"arquivos": {papel: texto
        ou dict já lido}, "estranhos": [...]}} (forma de `fonte_bruta`)."""
        return self._copia(fontes={**self._fontes, **fontes})

    def com_termos(self, texto):
        """Cópia com o texto do arquivo de termos em memória; "" : arquivo ausente."""
        return self._copia(termos=texto)

    def com_validacao(self, textos):
        """Cópia com o arquivo de termos em memória (`termos.registro.Textos`); None: arquivo
        ausente. É a fronteira de uma nova execução dos comandos de termos: o registro de
        leituras recomeça, e o texto passa a ser o entregue aqui (o mesmo corte que
        `com_config` faz para outra configuração)."""
        if textos is None:
            return self._copia(termos="", lidos={})
        return self._copia(lidos={}, termos="" if textos.termos is None else textos.termos)

    def com_sementes(self, texto, caminho=None):
        """Cópia com o texto do arquivo de sementes em memória; `caminho`, quando dado, é o
        que as mensagens nomeiam (o arquivo de `--sementes`)."""
        return self._copia(sementes=texto, caminho_sementes=caminho or self._caminho_sementes)

    def com_zotero(self, doc):
        """Cópia com a cópia da coleção do Zotero em memória (dict já lido)."""
        return self._copia(zotero=doc)

    def com_integracoes(self, zotero=None, metadados=None, tematres=None):
        """Cópia com os adapters entregues no lugar dos de rede (o autoteste entrega os em
        memória); os omitidos ficam como estavam."""
        novos = {k: v for k, v in (("zotero", zotero), ("metadados", metadados),
                                   ("tematres", tematres)) if v is not None}
        nova = self._copia(adapters={**self._adapters, **novos})
        nova._protocolo = self._protocolo        # as integrações não mudam o protocolo lido
        return nova

    def com_composicao(self, Classe):
        """Cópia com a classe compositora da base no lugar do padrão (`Composicao`); o
        compositor entregue fica fora do memo do derivado."""
        nova = self._copia(composicao=Classe)
        nova._protocolo = self._protocolo
        return nova

    def com_avaliacao(self, texto):
        """Cópia com o arquivo de avaliação em memória; "" é arquivo ausente."""
        return self._copia(avaliacao=texto)

    def com_config(self, cfg):
        """Cópia sob outra configuração, sem o registro de leituras e sem destino em memória
        da configuração anterior: os alvos de escrita são resolvidos pela configuração, e o
        texto que a execução leu passa a ser o dos arquivos de `cfg` (design da change 12,
        D2). Os textos em memória (`com_fontes`, `com_termos`, etc.) permanecem."""
        return self._copia(cfg=cfg, lidos={}, destino=None)

    def com_destino_em_memoria(self):
        """Cópia cujo destino é um dict em memória iniciado com os textos lidos (`_destino`,
        `{alvo: texto}`), no lugar do disco. O autoteste altera esse dict para simular a
        edição do pesquisador entre a leitura e a gravação; a conferência e a gravação de
        `grava`/`grava_varios` passam a agir sobre ele, e a gravação o atualiza."""
        return self._copia(destino=self._lidos.copy())