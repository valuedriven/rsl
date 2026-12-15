"""Validação agregada: execução sequencial das citações do guia.

`projeto validar --tudo` não tem conferência própria: executa, uma por vez e na ordem da
tabela de conferências transversais, a citação de cada linha marcada `conferência` ou
`leitura`, e relata o resultado com o caminho do conserto de cada reprovação. As citações
rodam por subprocesso (`sys.executable -m rsl <citação>`), na mesma raiz e com o mesmo
ambiente, em sequência e sem nova tentativa; o executor é injetável para o autoteste.
"""

import dataclasses
import json
import os
import subprocess
import sys
import time

from .. import catalogo as C
from .. import tabela_de_comandos as T
from ..erros import ErroRSL
from ..saida import GRAVIDADE, Saida, imprime_json, mais_grave

CMD = "python3 -m rsl"

# Tabela fechada do conserto por código de saída (design, decisão 4). Um código sem entrada
# reprova na montagem: a tabela é conferida na importação do módulo e ao montar a orientação.
ORIENTACAO = {
    Saida.CONFIGURACAO: "executar `python3 -m rsl projeto validar --configuracao`",
    Saida.PROTOCOLO_ILEGIVEL: "executar `python3 -m rsl projeto mostrar --gramatica`",
    Saida.DADOS: "abrir o arquivo nomeado na saída",
    Saida.FONTE_EXTERNA: (
        "a mensagem nomeia a fonte; com o Zotero, abrir o Zotero com o acesso local ou repetir "
        "com `--copia`, nunca repetir automaticamente"),
    Saida.REPROVADO: "seguir a orientação da própria saída",
    Saida.PARCIAL: "ver os casos não executados nomeados na saída",
    Saida.USO: "corrigir a citação no guia (argumento inválido)",
}


def confere_orientacao(tabela):
    """Recusa, nomeando-o, o código de saída diferente de OK sem entrada de orientação."""
    faltam = [c for c in Saida if c != Saida.OK and c not in tabela]
    if faltam:
        nomes = ", ".join(f"{c.value} {c.name}" for c in faltam)
        raise ValueError(f"código(s) de saída sem orientação na validação agregada: {nomes}")
    return tabela


confere_orientacao(ORIENTACAO)


def orientacao(codigo, tabela=None):
    """Orientação de `codigo`; `tabela` permite ao autoteste provar a montagem fechada."""
    tabela = ORIENTACAO if tabela is None else tabela
    codigo = Saida(codigo)
    if codigo == Saida.OK:
        return ""
    if codigo not in tabela:
        raise ValueError(f"código {codigo.value} {codigo.name} sem orientação")
    return tabela[codigo]


@dataclasses.dataclass
class Execucao:
    linha: object
    citacao: str
    argv: tuple
    codigo: Saida
    saida: str
    segundos: float


@dataclasses.dataclass
class Pulada:
    linha: object
    razao: str

    @property
    def citacao(self):
        return self.linha.nome


@dataclasses.dataclass
class Recusada:
    linha: object
    razao: str

    @property
    def citacao(self):
        return self.linha.nome


@dataclasses.dataclass
class Resultado:
    linhas: list
    executadas: list
    puladas: list
    recusadas: list
    codigo: Saida

    @property
    def aprovadas(self):
        return [e for e in self.executadas if e.codigo == Saida.OK]

    @property
    def reprovadas(self):
        return [e for e in self.executadas if e.codigo != Saida.OK]


def _op(opcoes, nome):
    if isinstance(opcoes, dict):
        return bool(opcoes.get(nome, False))
    return bool(getattr(opcoes, nome, False))


def _codigo(valor):
    try:
        return Saida(int(valor))
    except (TypeError, ValueError):
        return Saida.REPROVADO


def executar_em_subprocesso(argv, raiz=None):
    """Executor padrão: um subprocesso por citação, sem nova tentativa."""
    inicio = time.monotonic()
    proc = subprocess.run(
        [sys.executable, "-m", "rsl", *argv],
        cwd=str(raiz) if raiz is not None else None,
        env=dict(os.environ),
        capture_output=True, text=True, check=False)
    segundos = time.monotonic() - inicio
    return proc.returncode, proc.stdout, segundos


def _argv(cit, opcoes, comandos):
    """A citação com `--copia`/`--json` acrescentados só quando o comando os aceita."""
    argv = list(cit.texto.split())
    cmd = comandos.get(cit.caminho)
    validas = frozenset(cmd.opcoes) if cmd is not None else frozenset()
    if _op(opcoes, "copia") and "--copia" in validas and "--copia" not in argv:
        argv.append("--copia")
    if _op(opcoes, "json") and "--json" in validas and "--json" not in argv:
        argv.append("--json")
    return tuple(argv)


def _eh_autoteste(cit):
    return cit.caminho == ("projeto", "validar") and "--autoteste" in cit.opcoes


def _codigo_agregado(executadas, puladas):
    codigo = mais_grave(*(e.codigo for e in executadas))
    if codigo == Saida.OK and puladas:
        codigo = Saida.PARCIAL
    return codigo


def executa(linhas, opcoes, entradas, executor=None, raiz=None):
    """Executa as linhas marcadas `conferência` ou `leitura`, na ordem recebida.

    `entradas` é o `catalogo.Entradas` (ou o mapa de comandos) que diz quais opções cada
    citação aceita. O `executor` injetável recebe a tupla `argv` e devolve
    `(código, saída, segundos)`; sem ele, usa `executar_em_subprocesso`.
    """
    comandos = getattr(entradas, "comandos", entradas)
    if executor is None:
        def executor(argv):
            return executar_em_subprocesso(argv, raiz=raiz)
    executadas, puladas, recusadas = [], [], []
    for linha in linhas:
        if linha.classe in C.CLASSES_EXECUTADAS:
            if not linha.citacoes:
                recusadas.append(Recusada(linha, "linha sem citação de comando"))
                continue
            cit = linha.citacoes[0]
            if _op(opcoes, "sem_autoteste") and _eh_autoteste(cit):
                puladas.append(Pulada(linha, "pulada por `--sem-autoteste`"))
                continue
            argv = _argv(cit, opcoes, comandos)
            codigo, saida, segundos = executor(argv)
            executadas.append(Execucao(
                linha=linha, citacao=cit.texto, argv=argv, codigo=_codigo(codigo),
                saida=saida if saida is not None else "", segundos=float(segundos)))
        else:
            m = C.RAZAO_NAO.fullmatch(linha.classe)
            razao = (m.group(1).strip() if m
                     else (linha.classe or "sem classificação"))
            recusadas.append(Recusada(linha, razao))
    return Resultado(list(linhas), executadas, puladas, recusadas,
                     _codigo_agregado(executadas, puladas))


# ---------------------------------------------------------------------- conserto pelo guia
_ATRIBUTOS = {
    tuple(c.caminho.split()): frozenset(o.nome for o in c.opcoes if o.atributo)
    for c in T.COMANDOS
}


def _atributos_de(cit):
    return frozenset(o for o in cit.opcoes if o in _ATRIBUTOS.get(cit.caminho, frozenset()))


def _casa(executada, conserto):
    """Casa por caminho e atributo: opção que não é atributo não distingue a citação."""
    return (executada.caminho == conserto.caminho
            and _atributos_de(executada) == _atributos_de(conserto))


def conserto_do_guia(linhas, citacao_executada):
    """As linhas cuja coluna "Quando executar" cita a citação executada."""
    achadas = []
    for linha in linhas:
        if any(_casa(citacao_executada, k) for k in linha.conserto):
            achadas.append(linha)
    return achadas


# -------------------------------------------------------------------------- relatório
def _indentado(texto):
    linhas = (texto if texto is not None else "").rstrip("\n").split("\n")
    if linhas == [""]:
        linhas = ["(sem saída)"]
    return "\n".join("    " + x for x in linhas)


def _nome_codigo(codigo):
    return f"{codigo.value} {codigo.name}"


def _tempo(segundos):
    return f"{segundos:.2f} s"


def relato(resultado):
    """Forma textual nas cinco partes: resultado, tabela, reprovações, leituras e fora."""
    executadas = resultado.executadas
    aprovadas = resultado.aprovadas
    reprovadas = resultado.reprovadas
    out = [
        f"Validação agregada: {len(executadas)} rodada(s), {len(aprovadas)} aprovada(s), "
        f"{len(reprovadas)} reprovada(s), {len(resultado.puladas)} pulada(s)",
        "",
        "CITAÇÕES",
        "| Citação | Classe | Código | Tempo |",
        "| --- | --- | --- | --- |",
    ]
    for e in executadas:
        out.append(f"| `{e.citacao}` | {e.linha.classe} | {_nome_codigo(e.codigo)} | "
                   f"{_tempo(e.segundos)} |")
    for p in resultado.puladas:
        out.append(f"| `{p.linha.nome}` | {p.linha.classe} | pulada | — |")

    if reprovadas:
        out += ["", "REPROVAÇÕES (da mais grave para a menos grave)"]
        ordenadas = sorted(reprovadas, key=lambda e: GRAVIDADE.index(e.codigo))
        for e in ordenadas:
            out += [
                "",
                f"### {_nome_codigo(e.codigo)} — `{e.citacao}`",
                "Saída:",
                _indentado(e.saida),
                f"Orientação: {orientacao(e.codigo)}",
            ]
            consertos = conserto_do_guia(resultado.linhas, e.linha.citacoes[0])
            if consertos:
                out.append("Conserto pelo guia:")
                for linha in consertos:
                    out.append(f"  - `{linha.nome}` — {linha.quando}")
            else:
                out.append("Conserto pelo guia: nenhuma linha cita esta citação")
            out.append(f"Repetir: `{CMD} {' '.join(e.argv)}`")

    leituras = [e for e in executadas if e.linha.classe == "leitura"]
    if leituras:
        out += ["", "SAÍDAS DE LEITURA"]
        for e in leituras:
            out += [
                "",
                f"### `{e.citacao}` — {_nome_codigo(e.codigo)}",
                _indentado(e.saida),
            ]

    out += ["", "NÃO EXECUTADAS"]
    if not resultado.recusadas and not resultado.puladas:
        out.append("  —")
    for r in resultado.recusadas:
        out.append(f"  - `{r.linha.nome}` — {r.linha.classe}")
    for p in resultado.puladas:
        out.append(f"  - `{p.linha.nome}` — {p.razao}")
    return "\n".join(out)


def _saida_do_documento(e):
    if "--json" in e.argv:
        try:
            return json.loads(e.saida)
        except (TypeError, ValueError):
            return e.saida
    return e.saida


def documento(resultado):
    """O documento de `projeto validar --tudo --json`."""
    return {
        "executadas": [{
            "citacao": e.citacao,
            "classe": e.linha.classe,
            "codigo": int(e.codigo),
            "segundos": e.segundos,
            "saida": _saida_do_documento(e),
        } for e in resultado.executadas],
        "puladas": [{
            "citacao": p.linha.nome,
            "classe": p.linha.classe,
            "razao": p.razao,
        } for p in resultado.puladas],
        "recusadas": [{
            "citacao": r.linha.nome,
            "classe": r.linha.classe,
            "razao": r.razao,
        } for r in resultado.recusadas],
        "codigo": int(resultado.codigo),
    }


def cmd_validar(ctx, a):
    """Executa a validação agregada; erro de leitura do guia termina com o seu código."""
    try:
        entradas = C.carrega(ctx.config)
        guia = C.le_autorais(entradas)
    except ErroRSL as e:
        if _op(a, "json"):
            imprime_json({"erro": str(e), "codigo": int(e.codigo)})
        else:
            print(str(e))
        return e.codigo
    resultado = executa(guia.linhas, a, entradas, raiz=ctx.config.raiz)
    if _op(a, "json"):
        imprime_json(documento(resultado))
    else:
        print(relato(resultado))
    return resultado.codigo
