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
import tomllib

from . import gramatica as G
from .erros import ConfiguracaoInvalida

RAIZ = pathlib.Path(__file__).resolve().parent.parent.parent
VARIAVEL = "RSL_CONFIG"
NOME = "config.toml"

# Esquema do arquivo: seção → chaves. É a forma da configuração, não parâmetro do projeto.
# Chave fora do esquema reprova: chave com erro de grafia seria ignorada em silêncio. Uma
# entrada da seção pode ser uma subseção, `{nome: chaves}` (`[documentos.protocolo]`); a
# validação desce a ela, e `folhas` a percorre.
ESQUEMA = {
    "": (),
    "padroes": ("recorte_ano_min", "limiar_recuperacao_sementes", "sensibilidade",
                "divergencia_fidelidade", "fracao_cega", "capacidade_filtragem"),
    "conferencia": ("dimensoes_criterio", "dimensao_recorte"),
    "busca": ("ano_recencia", "amostra_sensibilidade"),
    "termos": ("pausa", "novas_tentativas", "espera_nova_tentativa"),
    "dados": ("pasta", "reservados", "registro", "validacao", "flexoes",
              "execucoes", "zotero", "metadados", "restauracao", "temporarios"),
    "saidas": ("pasta", "registros", "contagens", "ordem_filtragem", "fidelidade",
               "anatomia", "anatomia_consultas", "candidatos", "leitura_sensibilidade",
               "perda", "indicadores", "folha_sondagens"),
    "analise": ("pasta", "sensibilidade"),
    "documentos": ("plano", "informacoes_gerais", "guia", "buscas", "sementes", "avaliacao",
                   {"protocolo": ("busca", "analise")}),
    "zotero": ("seeds_library", "seeds_collection", "acesso", "search_library",
               "search_collection"),
    "metadados": ("campos",),
}
# Campos que o complemento preenche, de fonte externa, quando estão vazios no item.
CAMPOS_METADADOS = ("resumo", "palavras_chave", "idioma")
CAMPOS_METADADOS_PADRAO = ("resumo", "palavras_chave")
# Chaves do esquema que podem faltar. Nenhuma falta: as duas bibliotecas e as duas coleções do
# Zotero são obrigatórias, e cada uma nomeia o par a que pertence. A chave opcional continua
# possível por este conjunto, e quem precisar dela pede `Configuracao.exige`.
OPCIONAIS = set()
# Vias de acesso ao Zotero: a máquina do pesquisador ou a API web.
ACESSOS = ("local", "web")
# Chaves retiradas: a presença de qualquer uma reprova com mensagem própria, para que não
# haja segunda fonte que divirja em silêncio. Cada motivo termina com a correção: retirar
# a chave, ou renomeá-la quando o valor continua sob outro nome.
_RETIRAR = "; retirá-la"
_ESTRUTURAL = "o valor vem do protocolo (parâmetro estrutural, sem padrão)" + _RETIRAR
_PASTA_DA_BASE = ("o procedimento de busca e a sua fonte passaram à pasta de cada base, "
                  "localizada por `[documentos] buscas` (padrão com {sigla}, como "
                  "`buscas/{sigla}`), com `adaptador.toml`, `sondagens.toml`, "
                  "`estrategia.toml` e `procedimento.md`" + _RETIRAR)
_PROTOCOLOS = ("os dois protocolos ficam juntos na subseção `[documentos.protocolo]`: "
               "renomeá-la para `[documentos.protocolo] {}`, mantendo o valor")
RETIRADAS = {
    "protocolo": _PROTOCOLOS.format("busca"),
    "documentos.protocolo_analise": _PROTOCOLOS.format("analise"),
    "padroes.composicao": _ESTRUTURAL, "cores": _ESTRUTURAL, "fichas": _ESTRUTURAL,
    "instrumentos": _ESTRUTURAL, "idiomas": _ESTRUTURAL,
    "padroes.ancoras": "as âncoras vêm da coluna 'Âncora obrigatória' da tabela de facetas "
                       "do protocolo (parâmetro estrutural, sem padrão)" + _RETIRAR,
    "expressoes": f"executada e {G.EXPRESSAO_CONTROLE} são identificadas pela composição das expressões "
                  "do protocolo; o cabeçalho da tabela é forma e vem da gramática "
                  "(`python3 -m rsl gramatica mostrar`)" + _RETIRAR,
    "padroes.limiar_aderencia": "renomeada para `limiar_recuperacao_sementes`; renomeá-la, "
                                "mantendo o valor",
    "padroes.capacidade_triagem": "renomeada para `capacidade_filtragem`; renomeá-la, "
                                  "mantendo o valor",
    "saidas.ordem_triagem": "renomeada para `ordem_filtragem`; renomeá-la, mantendo o valor",
    "padroes.executada": "a executada é identificada pela composição (a única expressão "
                         "com grupo OR)" + _RETIRAR,
    "padroes.sonda": f"a {G.EXPRESSAO_CONTROLE} é identificada pela composição (a única expressão formada "
                     "só pelas âncoras)" + _RETIRAR,
    "conferencia.minimo_termos_string": "o mínimo de termos por string foi retirado, e o "
                                        "tamanho da STR resulta do controle terminológico "
                                        "(decisão de 2026-11-24)" + _RETIRAR,
    "documentos.flexoes": "o arquivo de exceções de flexão é dado alimentado pelo "
                          "pesquisador: a chave passou a `[dados] flexoes`; movê-la para "
                          "`[dados]`, mantendo o arquivo na pasta dos registros",
    "documentos.ficha": "o procedimento de busca de cada base passou a `procedimento.md` da "
                        "pasta da base, localizada por `[documentos] buscas` (padrão com "
                        "{sigla}, como `buscas/{sigla}`)" + _RETIRAR,
    "documentos.procedimento": _PASTA_DA_BASE,
    "documentos.procedimento_fonte": _PASTA_DA_BASE,
    "dados.sondagens": "o resultado de sondagem fica no bloco de resultados do "
                       "`sondagens.toml` da pasta da base (`[documentos] buscas`), gravado "
                       "por `sondagem executar`; não há arquivo de sondagens na pasta dos "
                       "registros" + _RETIRAR,
    "zotero.biblioteca": "renomeada para `[zotero] seeds_library`; renomeá-la, mantendo o "
                         "valor",
    "zotero.colecao": "renomeada para `[zotero] seeds_collection`; renomeá-la, mantendo o "
                      "valor",
    "zotero.library": "renomeada para `[zotero] search_library`; renomeá-la, mantendo o valor",
    "dados.evidencia": "a pasta de evidência foi retirada: a resposta bruta da consulta aos "
                       "termos não é versionada (o registro de `[dados] validacao` guarda "
                       "instrumento, termo encontrado e data), e a evidência da sondagem é o "
                       "próprio resultado registrado (no `sondagens.toml` da pasta da base), "
                       "sem arquivo de "
                       "evidência versionado; a exportação usada numa sondagem fica em "
                       "`[dados] temporarios`" + _RETIRAR,
    "dados.consulta_terminologica": "o resultado técnico foi absorvido pelo registro de "
                                    "`[dados] validacao`, uma tabela por termo do quadro, "
                                    "e a resposta bruta não é versionada" + _RETIRAR,
    "saidas.sensibilidade": "o arquivo de sensibilidade carrega a classificação do "
                            "pesquisador (campo `elegivel`) e é versionado: a chave passou "
                            "a `[analise] sensibilidade`; movê-la para `[analise]`, "
                            "ajustando a extensão do arquivo para `.toml`",
    "saidas.aderencia": "a planilha de aderência foi retirada: a indexação declarada é o "
                        "campo `bases` do arquivo de sementes, a recuperação se calcula com "
                        "`recuperacao medir` e o ensaio seco é `cobertura ensaiar`" + _RETIRAR,
    # Primeiro a chave, depois a seção: o caso mais provável é o config.toml antigo, com a
    # lista de colunas; a mensagem nomeia as duas chaves que substituem o formato antigo.
    "planilha.campos_validacao": "a lista de colunas do formato antigo foi retirada: o "
                                 "registro da validação, com recomendação e aceite do "
                                 "ReT, fica em `[dados] validacao` (TOML)" + _RETIRAR,
    "planilha": "a seção `[planilha]` foi retirada: o registro da validação, com "
                "recomendação e aceite do ReT, fica em `[dados] validacao` (TOML)" + _RETIRAR,
}
# Marcadores que cada padrão de caminho tem de conter. A fidelidade é por base e por
# expressão: sem a base no nome, a conferência de uma base sobrescreveria a de outra.
MARCADORES = {"documentos.buscas": "{sigla}",
              "saidas.fidelidade": ("{base}", "{expressao}"),
              "analise.sensibilidade": "{base}",
              "saidas.anatomia": "{base}",
              "saidas.anatomia_consultas": "{base}",
              "saidas.candidatos": "{base}",
              "saidas.leitura_sensibilidade": "{base}",
              "saidas.perda": "{base}",
              "saidas.folha_sondagens": "{base}"}


# O protocolo de busca: todo subcomando depende dele, e por isso a carga o confere.
PROTOCOLO_BUSCA = "documentos.protocolo.busca"
# Documentos cuja ausência a carga recusa; os demais, `documentos validar` reprova.
NA_CARGA = (PROTOCOLO_BUSCA,)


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
    for nome, sub in _entradas(ESQUEMA[secao]):
        if sub is None:
            saida.append(f"{secao}.{nome}")
        else:
            saida.extend(f"{secao}.{nome}.{s}" for s in sub)
    return saida


def documentos():
    """Chaves de documento: as folhas de `[documentos]`, sem os padrões com marcador
    (`{sigla}`), que não são um arquivo. Cada uma tem a ausência conferida na carga
    (`NA_CARGA`) ou em `documentos validar`, e em nenhum outro lugar."""
    return [c for c in folhas("documentos") if c not in MARCADORES]


def rotulo(chave):
    """A chave na forma do arquivo: `documentos.protocolo.busca` → `[documentos.protocolo]
    busca`."""
    secao, campo = chave.rsplit(".", 1)
    return f"[{secao}] {campo}"


def ausente(cfg, chave):
    """Mensagem do documento da chave que aponta arquivo ou pasta ausente, nomeando a chave e
    o caminho; None quando existe. A mesma forma na carga e em `documentos validar`."""
    if cfg.caminho(chave).exists():
        return None
    return (f"`{rotulo(chave)}` aponta {cfg.valor(chave)!r}, que não existe; corrigir o "
            f"caminho no {cfg.nome}")


def caminho_padrao():
    """O config.toml em uso: o de `RSL_CONFIG`, se definido; senão, o da raiz."""
    outro = os.environ.get(VARIAVEL)
    return pathlib.Path(outro) if outro else RAIZ / NOME


def _tem(dado, chave):
    atual = dado
    for parte in chave.split("."):
        if not isinstance(atual, dict) or parte not in atual:
            return False
        atual = atual[parte]
    return True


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


# Chaves de `[dados]` que têm de ficar dentro da pasta de `[dados] temporarios`, com o que
# cada uma guarda, para a mensagem: caches regeneráveis a partir do Zotero e das fontes.
DENTRO_DE_TEMPORARIOS = {
    "execucoes": "o cache das exportações",
    "zotero": "a cópia da coleção de sementes",
    "metadados": "o cache das respostas da OpenAlex e do Crossref",
    "restauracao": "os pontos de restauração",
}


def _texto(dado, nome, secao, chave):
    valor = dado[secao][chave]
    if not isinstance(valor, str) or not valor.strip():
        raise ConfiguracaoInvalida(f"{nome}: `[{secao}] {chave}` vazia ou de outro tipo")
    return valor


def _registros(dado, nome):
    """`[dados] pasta` é texto; `[dados] reservados`, lista de nomes relativos a ela."""
    _texto(dado, nome, "dados", "pasta")
    reservados = dado["dados"]["reservados"]
    if (not isinstance(reservados, list)
            or not all(isinstance(x, str) and x.strip() for x in reservados)):
        raise ConfiguracaoInvalida(f"{nome}: `[dados] reservados` não é lista de nomes de "
                                   f"arquivo: {reservados!r}")


def _temporarios(dado, nome, gitignore):
    """A pasta de temporários fica fora do controle de versão, e os caches
    (`DENTRO_DE_TEMPORARIOS`) e as saídas regeneráveis (`[saidas] pasta`) dentro dela:
    impedido na carga, e não detectado depois de gravado em `data/`. A pasta do juízo do
    pesquisador (`[analise] pasta`) é o oposto: versionada, fora dos temporários e do
    `.gitignore`. A exigência do `.gitignore` só vale para pasta dentro da raiz: fora dela,
    a pasta não entra no controle de versão, e o `.gitignore` da raiz não a alcança."""
    temporarios = dado["dados"]["temporarios"]
    for chave in ("temporarios", *DENTRO_DE_TEMPORARIOS):
        _texto(dado, nome, "dados", chave)
    saidas = _texto(dado, nome, "saidas", "pasta")
    analise = _texto(dado, nome, "analise", "pasta")
    pasta = (RAIZ / temporarios).resolve()
    try:
        relativa = pasta.relative_to(RAIZ)
    except ValueError:
        relativa = None
    if relativa is not None and not linha_ignorada(gitignore, relativa.as_posix(), pasta=True):
        raise ConfiguracaoInvalida(
            f"{nome}: a pasta de `[dados] temporarios` ({temporarios!r}) não está listada no "
            f"{pathlib.Path(gitignore).name} da raiz: o cache iria ao controle de versão. "
            f"Acrescentar `{relativa.as_posix()}/` ao .gitignore")
    for chave, conteudo in DENTRO_DE_TEMPORARIOS.items():
        valor = dado["dados"][chave]
        if not (RAIZ / valor).resolve().is_relative_to(pasta):
            raise ConfiguracaoInvalida(
                f"{nome}: `[dados] {chave}` ({valor!r}) fora de `[dados] temporarios` "
                f"({temporarios!r}): {conteudo} não se grava fora da pasta de temporários")
    if not (RAIZ / saidas).resolve().is_relative_to(pasta):
        raise ConfiguracaoInvalida(
            f"{nome}: `[saidas] pasta` ({saidas!r}) fora de `[dados] temporarios` "
            f"({temporarios!r}): as saídas regeneráveis não se gravam fora da pasta de "
            f"temporários nem entram no controle de versão")
    juizo = (RAIZ / analise).resolve()
    if juizo.is_relative_to(pasta):
        raise ConfiguracaoInvalida(
            f"{nome}: `[analise] pasta` ({analise!r}) dentro de `[dados] temporarios` "
            f"({temporarios!r}): o juízo do pesquisador sobre os resultados é versionado e "
            f"não fica na pasta de temporários")
    try:
        relativa_juizo = juizo.relative_to(RAIZ)
    except ValueError:
        relativa_juizo = None
    if relativa_juizo is not None and linha_ignorada(gitignore, relativa_juizo.as_posix(),
                                                     pasta=True):
        raise ConfiguracaoInvalida(
            f"{nome}: `[analise] pasta` ({analise!r}) listada no "
            f"{pathlib.Path(gitignore).name} da raiz: o juízo do pesquisador sobre os "
            f"resultados é versionado; retirar a linha do .gitignore")


def _secao(alvo, chaves, secao, nome, desconhecidas=True):
    """Confere uma seção (e as suas subseções): falta de seção ou de chave e, quando
    `desconhecidas`, chave fora do esquema."""
    if secao and not isinstance(alvo, dict):
        raise ConfiguracaoInvalida(f"{nome}: falta a seção `[{secao}]`")
    entradas = dict(_entradas(chaves))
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


def valida(dado, nome=NOME, gitignore=None):
    """Confere o esquema; levanta ConfiguracaoInvalida no primeiro defeito. Devolve o dado.
    `gitignore` substitui o `.gitignore` da raiz (autoteste)."""
    for chave, motivo in RETIRADAS.items():
        if _tem(dado, chave):
            raise ConfiguracaoInvalida(
                f"{nome}: a chave `{chave}` não pertence mais à configuração — {motivo}")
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
    if dado["zotero"]["acesso"] not in ACESSOS:
        raise ConfiguracaoInvalida(f"{nome}: `[zotero] acesso` {dado['zotero']['acesso']!r} "
                                   f"fora dos valores aceitos: {', '.join(ACESSOS)}")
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
    _registros(dado, nome)
    _temporarios(dado, nome, RAIZ / ".gitignore" if gitignore is None else gitignore)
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

    def __init__(self, dado, arquivo=None):
        self.arquivo = pathlib.Path(arquivo) if arquivo else RAIZ / NOME
        self.nome = self.arquivo.name
        self.dado = valida(dado, self.nome)

    def valor(self, chave):
        atual = self.dado
        for parte in chave.split("."):
            atual = atual[parte]
        return copy.deepcopy(atual)

    def caminho(self, chave):
        """Caminho da chave, resolvido contra a raiz (absoluto vale como está)."""
        return RAIZ / self.valor(chave)

    def saida(self, chave, **marcas):
        """Arquivo de saída `[saidas] <chave>`, dentro de `[saidas] pasta`; os marcadores
        (`{expressao}`, `{base}`) são preenchidos em minúsculas."""
        nome = self.valor(f"saidas.{chave}").format(
            **{k: str(v).lower() for k, v in marcas.items()})
        return self.caminho("saidas.pasta") / nome

    def analise(self, chave, **marcas):
        """Arquivo de juízo do pesquisador `[analise] <chave>`, dentro de `[analise] pasta`
        (versionada); os marcadores (`{base}`) são preenchidos em minúsculas. É o único
        caminho que o código conhece para a sensibilidade: o juízo não se grava em
        `[saidas]`."""
        nome = self.valor(f"analise.{chave}").format(
            **{k: str(v).lower() for k, v in marcas.items()})
        return self.caminho("analise.pasta") / nome

    def busca(self, sigla):
        """Pasta da base, relativa à raiz, pelo padrão `[documentos] buscas`."""
        return self.valor("documentos.buscas").replace(MARCADORES["documentos.buscas"],
                                                       sigla).rstrip("/")

    def arquivo_da_base(self, sigla, papel):
        """Arquivo de nome fixo da pasta da base (papel: adaptador, sondagens, estrategia ou
        procedimento), relativo à raiz."""
        from .gramatica import arquivo                              # noqa: PLC0415
        return f"{self.busca(sigla)}/{arquivo(papel)}"

    def procedimento(self, sigla):
        """O procedimento de busca de uma base (saída de `base gerar`): o
        `procedimento.md` da pasta da base, relativo à raiz."""
        return self.arquivo_da_base(sigla, "procedimento")

    def fonte(self, sigla):
        """A fonte do procedimento de busca de uma base: a pasta da base, relativa à raiz,
        com os três arquivos editáveis."""
        return self.busca(sigla)

    def raiz_das_buscas(self):
        """A pasta que contém as pastas das bases, relativa à raiz, quando o padrão
        `[documentos] buscas` termina na sigla (`buscas/{sigla}`); None quando não."""
        valor = self.valor("documentos.buscas").rstrip("/")
        marca = MARCADORES["documentos.buscas"]
        if not valor.endswith("/" + marca) or valor.count(marca) != 1:
            return None
        return valor[:-len(marca) - 1]

    def protocolo(self):
        """O protocolo de busca, `[documentos.protocolo] busca`, resolvido contra a raiz."""
        return self.caminho(PROTOCOLO_BUSCA)

    def sementes(self):
        """Arquivo de sementes; ausente termina com CONFIGURACAO, nomeando chave e caminho."""
        caminho = self.caminho("documentos.sementes")
        if not caminho.exists():
            raise ConfiguracaoInvalida(f"{self.nome}: a chave `documentos.sementes` aponta "
                                       f"{self.valor('documentos.sementes')!r}, que não existe")
        return caminho

    def biblioteca(self, chave="zotero.seeds_library"):
        """A biblioteca da chave, na forma da API (`groups/<id>` ou `users/<id>`)."""
        return biblioteca_zotero(self.valor(chave))

    def buscas(self):
        """(biblioteca, chave) da coleção das buscas: o par `[zotero] search_library` e
        `[zotero] search_collection`, ambos obrigatórios e sem padrão para outra biblioteca."""
        return self.biblioteca("zotero.search_library"), self.valor("zotero.search_collection")

    def exige(self, chave):
        """Valor de chave opcional do esquema; ausente é CONFIGURACAO, nomeando a chave."""
        secao, campo = chave.split(".")
        if campo not in self.dado.get(secao, {}):
            raise ConfiguracaoInvalida(f"{self.nome}: falta a chave `[{secao}] {campo}`")
        return self.valor(chave)

    def com(self, chave, valor):
        """Cópia com uma chave alterada, sem validar (para o autoteste)."""
        dado = copy.deepcopy(self.dado)
        alvo = dado
        partes = chave.split(".")
        for p in partes[:-1]:
            alvo = alvo.setdefault(p, {})
        alvo[partes[-1]] = valor
        return dado

    def sem(self, chave):
        """Cópia com uma chave retirada, sem validar (para o autoteste)."""
        dado = copy.deepcopy(self.dado)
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


def carrega(caminho=None):
    """Lê e valida o config.toml; confere que o protocolo de busca apontado existe."""
    caminho = pathlib.Path(caminho) if caminho else caminho_padrao()
    if not caminho.exists():
        raise ConfiguracaoInvalida(f"{caminho.name} ausente em {caminho.parent}")
    try:
        with caminho.open("rb") as fh:
            dado = tomllib.load(fh)
    except tomllib.TOMLDecodeError as e:
        raise ConfiguracaoInvalida(f"{caminho} não é TOML válido: {e}") from None
    return confere_carga(Configuracao(dado, caminho))
