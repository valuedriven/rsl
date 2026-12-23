"""Configuração: o `config.toml` da raiz, carregado sob demanda e validado pelo esquema.

O único caminho fixado é o do próprio `config.toml`, na raiz do projeto. A variável de
ambiente `RSL_CONFIG` aponta outro arquivo; existe para ensaio e autoteste (configuração
inválida, saídas num diretório temporário) e não é parâmetro do projeto.

Caminhos da configuração são relativos à raiz do projeto; caminho absoluto vale como está.
"""

import copy
import math
import os
import pathlib
import re

from .dominio import comum as C
from .arquivos import TOMLDecodeError, le_toml
from .erros import ConfiguracaoInvalida
from .saida import LARGURA_PADRAO

RAIZ = pathlib.Path(__file__).resolve().parent.parent.parent
VARIAVEL = "RSL_CONFIG"
NOME = "config.toml"

# Esquema do arquivo: seção → chaves. É a forma da configuração, não parâmetro do projeto.
# Chave fora do esquema reprova: chave com erro de grafia seria ignorada em silêncio. Uma
# entrada da seção pode ser uma subseção, `{nome: chaves}` (`[gestao.plano]`); a
# validação desce a ela, e `folhas` a percorre.
ESQUEMA = {
    "": (),
    "padroes": ("recorte_ano_min", "limiar_recuperacao_sementes", "sensibilidade",
                "divergencia_fidelidade", "fracao_cega", "capacidade_filtragem"),
    "conferencia": ("dimensoes_criterio", "dimensao_recorte"),
    "busca": ("ano_recencia", "amostra_sensibilidade"),
    "termos": ("pausa", "novas_tentativas", "espera_nova_tentativa"),
    "protocolo": ("pasta", "questoes", "controle_terminologico", "expressoes", "criterios",
                  "revocacao", "fontes", "procedimentos", "instrumentos", "analise", "geral",
                  "sementes", "glossario", "termos"),
    "guia": ("pasta", "fluxo", "conferencias", "indices", "apoio", "catalogo"),
    "gestao": ("pasta", "modelo_protocolo", "modelo_plano", "avaliacao",
               {"plano": ("introducao", "escopo", "cronograma", "recursos", "custos",
                          "qualidade", "riscos", "uso_ia")}),
    "execucao": ("pasta", "buscas", "sensibilidade", "mapeamento_zotero",
                 "instantaneo_prisma"),
    "relato": ("pasta", "protocolo", "plano", "avaliacao"),
    "temporarios": ("pasta", "execucoes", "zotero", "metadados", "restauracao",
                   "usar_cache"),
    "saidas": ("pasta", "registros", "contagens", "ordem_filtragem", "fidelidade",
               "anatomia", "anatomia_consultas", "candidatos", "leitura_sensibilidade",
               "perda", "indicadores", "folha_sondagens"),
    "zotero": ("seeds_library", "seeds_collection", "acesso", "search_library",
               "search_collection"),
    "metadados": ("campos",),
    "apresentacao": ("largura",),
}
# As entidades versionadas, cada uma com a sua `pasta` fechada, e a seção dos temporários.
# Toda chave de caminho de uma entidade fica dentro da sua pasta. `relato` guarda as saídas
# finais da revisão, geradas a partir das demais (o protocolo de busca legível, o plano
# legível e o retrato datado do dossiê); `guia` guarda o guia de procedimentos, na pasta
# própria da raiz.
ENTIDADES = ("protocolo", "gestao", "execucao", "relato", "guia")
# Chaves do protocolo: um arquivo TOML por entidade da revisão (informações gerais, protocolo
# de busca e análise), na ordem do protocolo legível.
CHAVES_DO_PROTOCOLO = ("geral", "questoes", "controle_terminologico", "expressoes",
                       "criterios", "revocacao", "fontes", "procedimentos", "instrumentos",
                       "analise")
# Campos que o complemento preenche, de fonte externa, quando estão vazios no item.
CAMPOS_METADADOS = ("resumo", "palavras_chave", "idioma")
CAMPOS_METADADOS_PADRAO = ("resumo", "palavras_chave")
# Chaves do esquema que podem faltar. As duas bibliotecas e as duas coleções do Zotero são
# obrigatórias, e cada uma nomeia o par a que pertence. `usar_cache` falta por padrão, e a
# ausência vale falso (`Configuracao.usar_cache`); as demais chaves, quem precisar, pede
# `Configuracao.exige`.
OPCIONAIS = {"temporarios.usar_cache", "apresentacao.largura"}
# Vias de acesso ao Zotero: a máquina do pesquisador ou a API web.
ACESSOS = ("local", "web")
# Marcadores que cada padrão de caminho tem de conter. A fidelidade é por base e por
# expressão: sem a base no nome, a conferência de uma base sobrescreveria a de outra.
MARCADORES = {"execucao.buscas": "{sigla}",
              "saidas.fidelidade": ("{base}", "{expressao}"),
              "execucao.sensibilidade": "{base}",
              "saidas.anatomia": "{base}",
              "saidas.anatomia_consultas": "{base}",
              "saidas.candidatos": "{base}",
              "saidas.leitura_sensibilidade": "{base}",
              "saidas.perda": "{base}",
              "saidas.folha_sondagens": "{base}"}


# Os arquivos do protocolo de busca: todo subcomando depende deles, e por isso a carga os
# confere, um a um, nomeando a chave e o caminho.
ARQUIVOS_DO_PROTOCOLO = tuple(f"protocolo.{c}" for c in CHAVES_DO_PROTOCOLO)
# Documentos cuja ausência a carga recusa; os demais, `projeto validar --configuracao` reprova.
NA_CARGA = ARQUIVOS_DO_PROTOCOLO


def _entradas(chaves):
    """(nome, subchaves ou None) de cada entrada de uma seção do esquema."""
    for e in chaves:
        if isinstance(e, dict):
            yield from e.items()
        else:
            yield e, None


def folhas(secao):
    """Chaves completas dos valores de uma seção do esquema, descendo à subseção."""
    saida = []
    raiz, _, resto = secao.partition(".")
    chaves = ESQUEMA[raiz]
    if resto:
        chaves = dict(_entradas(chaves))[resto]
        return [f"{secao}.{nome}" for nome in chaves]
    for nome, sub in _entradas(chaves):
        if sub is None:
            saida.append(f"{secao}.{nome}")
        else:
            saida.extend(f"{secao}.{nome}.{s}" for s in sub)
    return saida


def documentos():
    """Chaves de documento: as folhas de `[protocolo]`, `[gestao]` e `[gestao.plano]`, sem a
    `pasta` de cada entidade nem os padrões com marcador, que não são um arquivo. Cada uma
    tem a ausência conferida na carga
    (`NA_CARGA`) ou em `projeto validar --configuracao`, e em nenhum outro lugar."""
    return [c for secao in ("protocolo", "gestao") for c in folhas(secao)
            if c not in MARCADORES and not c.endswith(".pasta")]


def rotulo(chave):
    """A chave na forma do arquivo: `gestao.plano.escopo` → `[gestao.plano]
    escopo`."""
    secao, campo = chave.rsplit(".", 1)
    return f"[{secao}] {campo}"


def ausente(cfg, chave):
    """Mensagem do documento da chave que aponta arquivo ou pasta ausente, nomeando a chave e
    o caminho; None quando existe. A mesma forma na carga e em `projeto validar --configuracao`."""
    if cfg.caminho(chave).exists():
        return None
    return (f"`{rotulo(chave)}` aponta {cfg.valor(chave)!r}, que não existe; corrigir o "
            f"caminho no {cfg.nome}")


def caminho_padrao():
    """O config.toml em uso: o de `RSL_CONFIG`, se definido; senão, o da raiz."""
    outro = os.environ.get(VARIAVEL)
    return pathlib.Path(outro) if outro else RAIZ / NOME


_BIBLIOTECA = re.compile(r"(groups|users)/\d+")
_CHAVE_ZOTERO = re.compile(r"[A-Z0-9]{8}")


def biblioteca_zotero(valor):
    """A biblioteca na forma da API (`groups/<id>` ou `users/<id>`); None quando fora dessa
    forma. O endereço da biblioteca no site não vale: o id é o que a API usa, e a forma única
    dispensa normalização."""
    if not isinstance(valor, str):
        return None
    valor = valor.strip()
    return valor if _BIBLIOTECA.fullmatch(valor) else None


def chave_zotero(valor):
    """A chave de coleção do Zotero (oito caracteres maiúsculos: letras e dígitos); None quando
    fora dessa forma. Separa a chave do nome da coleção já na carga."""
    if not isinstance(valor, str):
        return None
    valor = valor.strip()
    return valor if _CHAVE_ZOTERO.fullmatch(valor) else None


def linha_ignorada(gitignore, nome, pasta=False):
    """O `.gitignore` lista `nome` como linha própria (`nome` ou `/nome`; para pasta, também
    `nome/` e `/nome/`, que no `.gitignore` só casam com pasta)."""
    gitignore = pathlib.Path(gitignore)
    if not gitignore.exists():
        return False
    nome = nome.strip("/")
    aceitas = {nome, f"/{nome}"} | ({f"{nome}/", f"/{nome}/"} if pasta else set())
    return any(l.strip() in aceitas
               for l in gitignore.read_text(encoding="utf-8").splitlines())


# Chaves de `[temporarios]` que têm de ficar dentro da pasta de `[temporarios] pasta`, com o
# que cada uma guarda, para a mensagem: caches regeneráveis a partir do Zotero e das fontes.
DENTRO_DE_TEMPORARIOS = {
    "execucoes": "o cache das exportações",
    "zotero": "o instantâneo da coleção de sementes",
    "metadados": "o cache das respostas da OpenAlex e do Crossref",
    "restauracao": "os pontos de restauração",
}
# O que cada entidade guarda, para a mensagem de pasta nos temporários.
GUARDA = {
    "protocolo": "o protocolo",
    "gestao": "a gestão da revisão",
    "execucao": "o artefato da execução",
    "relato": "o relato",
    "guia": "o guia de procedimentos",
}


def _texto(dado, nome, secao, chave):
    valor = dado[secao][chave]
    if not isinstance(valor, str) or not valor.strip():
        raise ConfiguracaoInvalida(f"{nome}: `[{secao}] {chave}` vazia ou de outro tipo")
    return valor


def _relativa(caminho):
    """Caminho resolvido relativo à raiz; None quando fora dela."""
    try:
        return (RAIZ / caminho).resolve().relative_to(RAIZ)
    except ValueError:
        return None


def _chaves_da_entidade(dado, entidade):
    """(rótulo, valor) de cada chave de caminho da entidade, `pasta` à parte, descendo à
    subseção (`[gestao.plano]`)."""
    for secao in (entidade, f"{entidade}.plano"):
        alvo = dado[entidade] if secao == entidade else dado[entidade].get("plano")
        if not isinstance(alvo, dict):
            continue
        for chave, valor in alvo.items():
            if secao == entidade and chave == "pasta" or isinstance(valor, dict):
                continue
            yield f"[{secao}] {chave}", valor


class DadoDeEnsaio(dict):
    """Cópia da configuração feita por `com` e `sem`, para o autoteste: o caso que redireciona um
    arquivo para um diretório temporário o deixa fora da pasta da entidade. A `Configuracao`
    construída sobre ela não confere a chave dentro da pasta; essa conferência é do
    `config.toml` real, tem casos próprios (que chamam `valida` direto) e não é afrouxada."""


def _entidades(dado, nome, gitignore, dentro=True):
    """As pastas versionadas e a pasta de temporários.

    Cada entidade tem `pasta`, e toda chave de caminho dela fica dentro. Nenhuma pasta
    versionada fica dentro dos temporários, é ignorada pelo `.gitignore` ou se sobrepõe a
    outra: o artefato da entidade é versionado. A pasta dos temporários é o oposto: listada
    no `.gitignore` (quando dentro da raiz), com os caches e as saídas regeneráveis dentro dela.
    """
    gitignore = pathlib.Path(gitignore)
    for chave in ("pasta", *DENTRO_DE_TEMPORARIOS):
        _texto(dado, nome, "temporarios", chave)
    temporarios = dado["temporarios"]["pasta"]
    saidas = _texto(dado, nome, "saidas", "pasta")
    pasta_tmp = (RAIZ / temporarios).resolve()
    relativa = _relativa(temporarios)
    if relativa is not None and not linha_ignorada(gitignore, relativa.as_posix(), pasta=True):
        raise ConfiguracaoInvalida(
            f"{nome}: a pasta de `[temporarios] pasta` ({temporarios!r}) não está listada no "
            f"{gitignore.name} da raiz: o cache iria ao controle de versão. "
            f"Acrescentar `{relativa.as_posix()}/` ao .gitignore")
    for chave, conteudo in DENTRO_DE_TEMPORARIOS.items():
        valor = dado["temporarios"][chave]
        if not (RAIZ / valor).resolve().is_relative_to(pasta_tmp):
            raise ConfiguracaoInvalida(
                f"{nome}: `[temporarios] {chave}` ({valor!r}) fora de `[temporarios] pasta` "
                f"({temporarios!r}): {conteudo} não se grava fora da pasta de temporários")
    if not (RAIZ / saidas).resolve().is_relative_to(pasta_tmp):
        raise ConfiguracaoInvalida(
            f"{nome}: `[saidas] pasta` ({saidas!r}) fora de `[temporarios] pasta` "
            f"({temporarios!r}): as saídas regeneráveis não se gravam fora da pasta de "
            f"temporários nem entram no controle de versão")
    pastas = {}
    for entidade in ENTIDADES:
        pasta = _texto(dado, nome, entidade, "pasta")
        resolvida = (RAIZ / pasta).resolve()
        if resolvida.is_relative_to(pasta_tmp):
            raise ConfiguracaoInvalida(
                f"{nome}: `[{entidade}] pasta` ({pasta!r}) dentro de `[temporarios] pasta` "
                f"({temporarios!r}): {GUARDA[entidade]} é versionado e não fica na pasta de "
                f"temporários")
        rel = _relativa(pasta)
        if rel is not None and linha_ignorada(gitignore, rel.as_posix(), pasta=True):
            raise ConfiguracaoInvalida(
                f"{nome}: `[{entidade}] pasta` ({pasta!r}) listada no {gitignore.name} da "
                f"raiz: {GUARDA[entidade]} é versionado; retirar a linha do .gitignore")
        for rotulo_, valor in _chaves_da_entidade(dado, entidade):
            if not isinstance(valor, str) or not valor.strip():
                raise ConfiguracaoInvalida(f"{nome}: `{rotulo_}` vazia ou de outro tipo")
            if not dentro:
                continue
            if not (RAIZ / valor).resolve().is_relative_to(resolvida):
                raise ConfiguracaoInvalida(
                    f"{nome}: `{rotulo_}` ({valor!r}) fora de `[{entidade}] pasta` "
                    f"({pasta!r}): o artefato de uma entidade fica na pasta dela")
        pastas[entidade] = (f"[{entidade}] pasta", resolvida)
    itens = list(pastas.values())
    for i, (rot_a, a) in enumerate(itens):
        for rot_b, b in itens[i + 1:]:
            if a.is_relative_to(b) or b.is_relative_to(a):
                raise ConfiguracaoInvalida(
                    f"{nome}: `{rot_a}` e `{rot_b}` se sobrepõem: cada entidade tem a sua "
                    f"pasta, e nenhuma fica dentro da outra")


def _secao(alvo, chaves, secao, nome, desconhecidas=True):
    """Confere uma seção (e as suas subseções): falta de seção ou de chave e, quando
    `desconhecidas`, chave fora do esquema."""
    entradas = dict(_entradas(chaves))
    if secao and not isinstance(alvo, dict):
        if alvo is None and all(sub is None and f"{secao}.{chave}" in OPCIONAIS
                                for chave, sub in entradas.items()):
            return
        raise ConfiguracaoInvalida(f"{nome}: falta a seção `[{secao}]`")
    for chave, sub in entradas.items():
        completa = f"{secao}.{chave}" if secao else chave
        if sub is not None:
            _secao(alvo.get(chave), sub, completa, nome)
        elif chave not in alvo and completa not in OPCIONAIS:
            raise ConfiguracaoInvalida(f"{nome}: falta a chave `{completa}`")
    if desconhecidas:
        fora = sorted(set(alvo) - set(entradas))
        if fora:
            raise ConfiguracaoInvalida(f"{nome}: chave desconhecida em `[{secao}]`: {fora}")


def valida(dado, nome=NOME, gitignore=None, dentro=True):
    """Confere o esquema; levanta ConfiguracaoInvalida no primeiro defeito. Devolve o dado.
    `gitignore` substitui o `.gitignore` da raiz (autoteste). `dentro=False` pula só a conferência
    de chave dentro da pasta da entidade (o construtor a usa para `DadoDeEnsaio`)."""
    for secao, chaves in ESQUEMA.items():
        if secao:
            _secao(dado.get(secao), chaves, secao, nome)
        else:
            _secao(dado, chaves, secao, nome, desconhecidas=False)
    for chave in dado:
        if chave not in ESQUEMA and chave not in dict(_entradas(ESQUEMA[""])):
            raise ConfiguracaoInvalida(f"{nome}: chave ou seção desconhecida `{chave}`")
    for chave, marcas in MARCADORES.items():
        secao, campo = chave.split(".")
        valor = dado[secao][campo]
        for marca in (marcas,) if isinstance(marcas, str) else marcas:
            if not isinstance(valor, str) or marca not in valor:
                raise ConfiguracaoInvalida(f"{nome}: `{chave}` {valor!r} não contém {marca}")
    for chave in ("seeds_library", "search_library"):
        if biblioteca_zotero(dado["zotero"][chave]) is None:
            raise ConfiguracaoInvalida(
                f"{nome}: `zotero.{chave}` {dado['zotero'][chave]!r} fora da forma "
                f"groups/<id> ou users/<id>; o endereço da biblioteca no site não vale")
    for chave in ("seeds_collection", "search_collection"):
        if chave_zotero(dado["zotero"][chave]) is None:
            raise ConfiguracaoInvalida(
                f"{nome}: `zotero.{chave}` {dado['zotero'][chave]!r} fora da forma da chave "
                f"de coleção do Zotero (oito caracteres maiúsculos)")
    largura = dado.get("apresentacao", {}).get("largura")
    if largura is not None and (not isinstance(largura, int) or isinstance(largura, bool)
                                or not 40 <= largura <= 200):
        raise ConfiguracaoInvalida(
            f"{nome}: `[apresentacao] largura` fora do domínio inteiro 40–200: {largura!r}")
    if dado["zotero"]["acesso"] not in ACESSOS:
        raise ConfiguracaoInvalida(f"{nome}: `[zotero] acesso` {dado['zotero']['acesso']!r} "
                                   f"fora dos valores aceitos: {', '.join(ACESSOS)}")
    # Modo de cache local: booleano, ausente vale falso (`Configuracao.usar_cache`). Inteiro
    # 0/1 também é booleano em Python, e não se aceita: o valor tem de ser `true` ou `false`.
    usar_cache = dado["temporarios"].get("usar_cache", False)
    if not isinstance(usar_cache, bool):
        raise ConfiguracaoInvalida(
            f"{nome}: `[temporarios] usar_cache` {usar_cache!r} fora da forma exigida, "
            f"booleano (true ou false)")
    campos = dado["metadados"]["campos"]
    if not isinstance(campos, list) or any(not isinstance(c, str) or c not in CAMPOS_METADADOS
                                           for c in campos):
        raise ConfiguracaoInvalida(
            f"{nome}: `[metadados] campos` {campos!r} fora dos valores aceitos: "
            f"{', '.join(CAMPOS_METADADOS)}")
    if len(set(campos)) != len(campos):
        raise ConfiguracaoInvalida(f"{nome}: `[metadados] campos` {campos!r} repete um campo")
    pausa = dado["termos"]["pausa"]
    if (not isinstance(pausa, (int, float)) or isinstance(pausa, bool)
            or not math.isfinite(pausa) or pausa < 0):
        raise ConfiguracaoInvalida(
            f"{nome}: `[termos] pausa` fora da forma exigida, número finito não negativo: "
            f"{pausa!r}")
    # Teto de duas novas tentativas: o que o AGENTS.md §9 autoriza para o erro de rede
    # transitório. Ampliá-lo exige emendar o contrato, não só a configuração.
    novas = dado["termos"]["novas_tentativas"]
    if not isinstance(novas, int) or isinstance(novas, bool) or not 0 <= novas <= 2:
        raise ConfiguracaoInvalida(
            f"{nome}: `[termos] novas_tentativas` fora da forma exigida, inteiro de 0 a 2 "
            f"(teto do AGENTS.md §9): {novas!r}")
    espera = dado["termos"]["espera_nova_tentativa"]
    if (not isinstance(espera, (int, float)) or isinstance(espera, bool)
            or not math.isfinite(espera) or espera <= 0):
        raise ConfiguracaoInvalida(
            f"{nome}: `[termos] espera_nova_tentativa` fora da forma exigida, número finito "
            f"positivo: {espera!r}")
    _entidades(dado, nome, RAIZ / ".gitignore" if gitignore is None else gitignore, dentro)
    # Todo padrão de qualidade é validado no mesmo domínio da tabela do protocolo, mesmo
    # quando o protocolo declara o parâmetro: um padrão inválido não fica latente.
    for chave in ("limiar_recuperacao_sementes", "divergencia_fidelidade", "fracao_cega"):
        valor = dado["padroes"][chave]
        if (not isinstance(valor, (int, float)) or isinstance(valor, bool)
                or not 0 <= valor <= 1):
            raise ConfiguracaoInvalida(f"{nome}: `padroes.{chave}` fora do intervalo 0–1: "
                                       f"{valor!r}")
    capacidade = dado["padroes"]["capacidade_filtragem"]
    if not isinstance(capacidade, int) or isinstance(capacidade, bool) or capacidade < 1:
        raise ConfiguracaoInvalida(f"{nome}: `padroes.capacidade_filtragem` fora da forma "
                                   f"exigida, inteiro positivo: {capacidade!r}")
    lo, hi = dado["padroes"]["sensibilidade"]
    if not lo < hi:
        raise ConfiguracaoInvalida(f"{nome}: `padroes.sensibilidade` com inferior ≥ "
                                   f"superior: {[lo, hi]}")
    if not (0 <= lo and hi <= 1):
        raise ConfiguracaoInvalida(f"{nome}: `padroes.sensibilidade` fora do intervalo "
                                   f"0–1: {[lo, hi]}")
    return dado


class Configuracao:
    """A configuração validada, com os caminhos resolvidos contra a raiz do projeto."""

    def __init__(self, dado, arquivo=None, raiz=None):
        self.raiz = pathlib.Path(raiz) if raiz is not None else RAIZ
        self.arquivo = pathlib.Path(arquivo) if arquivo else self.raiz / NOME
        self.nome = self.arquivo.name
        self.dado = valida(dado, self.nome, dentro=not isinstance(dado, DadoDeEnsaio))

    def relativo(self, caminho):
        """Caminho relativo à raiz desta configuração quando possível; absoluto quando não."""
        try:
            return str(pathlib.Path(caminho).resolve().relative_to(self.raiz))
        except ValueError:
            return str(caminho)

    def valor(self, chave):
        atual = self.dado
        for parte in chave.split("."):
            atual = atual[parte]
        return copy.deepcopy(atual)

    def caminho(self, chave):
        """Caminho da chave, resolvido contra a raiz (absoluto vale como está)."""
        return self.raiz / self.valor(chave)

    def saida(self, chave, **marcas):
        """Arquivo de saída `[saidas] <chave>`, dentro de `[saidas] pasta`; os marcadores
        (`{expressao}`, `{base}`) são preenchidos em minúsculas."""
        nome = self.valor(f"saidas.{chave}").format(
            **{k: str(v).lower() for k, v in marcas.items()})
        return self.caminho("saidas.pasta") / nome

    def execucao(self, chave, **marcas):
        """Arquivo de execução `[execucao] <chave>` com marcadores (`{base}`), preenchidos em
        minúsculas. É o único caminho que o código conhece para a sensibilidade: o juízo do
        pesquisador não se grava em `[saidas]`."""
        return self.raiz / self.valor(f"execucao.{chave}").format(
            **{k: str(v).lower() for k, v in marcas.items()})

    def busca(self, sigla):
        """Pasta da base, relativa à raiz, pelo padrão `[execucao] buscas`."""
        return self.valor("execucao.buscas").replace(MARCADORES["execucao.buscas"],
                                                       sigla).rstrip("/")

    def arquivo_da_base(self, sigla, papel):
        """Arquivo de nome fixo da pasta da base (papel: adaptador, sondagens, estrategia ou
        procedimento), relativo à raiz."""
        from .adaptadores import arquivo                              # noqa: PLC0415
        return f"{self.busca(sigla)}/{arquivo(papel)}"

    def procedimento(self, sigla):
        """O procedimento de busca de uma base (saída de `buscas gerar`): o
        `procedimento.md` da pasta da base, relativo à raiz."""
        return self.arquivo_da_base(sigla, "procedimento")

    def fonte(self, sigla):
        """A fonte do procedimento de busca de uma base: a pasta da base, relativa à raiz,
        com os três arquivos editáveis."""
        return self.busca(sigla)

    def raiz_das_buscas(self):
        """A pasta que contém as pastas das bases, relativa à raiz, quando o padrão
        `[execucao] buscas` termina na sigla (`buscas/{sigla}`); None quando não."""
        valor = self.valor("execucao.buscas").rstrip("/")
        marca = MARCADORES["execucao.buscas"]
        if not valor.endswith("/" + marca) or valor.count(marca) != 1:
            return None
        return valor[:-len(marca) - 1]

    def arquivos_do_protocolo(self):
        """Os dez arquivos do protocolo, `{chave: caminho}` na ordem de
        `CHAVES_DO_PROTOCOLO`, resolvidos contra a raiz."""
        return {c: self.caminho(f"protocolo.{c}") for c in CHAVES_DO_PROTOCOLO}

    def sementes(self):
        """Arquivo de sementes; ausente termina com CONFIGURACAO, nomeando chave e caminho."""
        caminho = self.caminho("protocolo.sementes")
        if not caminho.exists():
            raise ConfiguracaoInvalida(f"{self.nome}: a chave `protocolo.sementes` aponta "
                                       f"{self.valor('protocolo.sementes')!r}, que não existe")
        return caminho

    def biblioteca(self, chave="zotero.seeds_library"):
        """A biblioteca da chave, na forma da API (`groups/<id>` ou `users/<id>`)."""
        return biblioteca_zotero(self.valor(chave))

    def buscas(self):
        """(biblioteca, chave) da coleção das buscas: o par `[zotero] search_library` e
        `[zotero] search_collection`, ambos obrigatórios e sem padrão para outra biblioteca."""
        return self.biblioteca("zotero.search_library"), self.valor("zotero.search_collection")

    def usar_cache(self):
        """Modo de cache local: `[temporarios] usar_cache`; ausente vale falso. É o único
        ponto que lê a chave, e o `cache.py` a recebe daqui."""
        return bool(self.dado["temporarios"].get("usar_cache", False))

    def largura(self):
        """Largura máxima da saída textual: `[apresentacao] largura`; ausente vale 80."""
        return self.dado.get("apresentacao", {}).get("largura", LARGURA_PADRAO)

    def exige(self, chave):
        """Valor de chave opcional do esquema; ausente é CONFIGURACAO, nomeando a chave."""
        secao, campo = chave.split(".")
        if campo not in self.dado.get(secao, {}):
            raise ConfiguracaoInvalida(f"{self.nome}: falta a chave `[{secao}] {campo}`")
        return self.valor(chave)

    def com(self, chave, valor):
        """Cópia com uma chave alterada, sem validar (para o autoteste)."""
        dado = DadoDeEnsaio(copy.deepcopy(self.dado))
        alvo = dado
        partes = chave.split(".")
        for p in partes[:-1]:
            alvo = alvo.setdefault(p, {})
        alvo[partes[-1]] = valor
        return dado

    def sem(self, chave):
        """Cópia com uma chave retirada, sem validar (para o autoteste)."""
        dado = DadoDeEnsaio(copy.deepcopy(self.dado))
        alvo = dado
        partes = chave.split(".")
        for p in partes[:-1]:
            alvo = alvo[p]
        del alvo[partes[-1]]
        return dado


def relativo(caminho):
    """Caminho relativo à raiz quando possível; absoluto quando não."""
    try:
        return str(pathlib.Path(caminho).resolve().relative_to(RAIZ))
    except ValueError:
        return str(caminho)


def confere_carga(cfg):
    """Recusa com CONFIGURACAO o documento de `NA_CARGA` ausente, nomeando chave e
    caminho. Devolve a configuração."""
    for chave in NA_CARGA:
        motivo = ausente(cfg, chave)
        if motivo:
            raise ConfiguracaoInvalida(f"{cfg.nome}: {motivo}")
    return cfg


def largura_do_arquivo(caminho=None):
    """`[apresentacao] largura` lida direto do arquivo antes da carga, para a ajuda e o
    erro de uso; 80 se o arquivo estiver ausente ou ilegível, se a configuração não validar,
    ou se a chave faltar, for de outro tipo ou estiver fora do domínio 40–200."""
    caminho = pathlib.Path(caminho) if caminho else caminho_padrao()
    try:
        dado = le_toml(caminho.read_text(encoding="utf-8"))
        cfg = Configuracao(dado, caminho)
        valor = cfg.largura()
    except (OSError, UnicodeDecodeError, TOMLDecodeError, AttributeError, TypeError,
            ConfiguracaoInvalida):
        return LARGURA_PADRAO
    if isinstance(valor, int) and not isinstance(valor, bool) and 40 <= valor <= 200:
        return valor
    return LARGURA_PADRAO


def carrega(caminho=None):
    """Lê e valida o config.toml; confere que o protocolo de busca apontado existe."""
    caminho = pathlib.Path(caminho) if caminho else caminho_padrao()
    if not caminho.exists():
        raise ConfiguracaoInvalida(f"{caminho.name} ausente em {caminho.parent}")
    try:
        dado = le_toml(caminho.read_text(encoding="utf-8"))
    except TOMLDecodeError as e:
        raise ConfiguracaoInvalida(f"{caminho} não é TOML válido: {e}") from None
    return confere_carga(Configuracao(dado, caminho))
