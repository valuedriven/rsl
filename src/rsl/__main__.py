"""Ponto de entrada único: `python3 -m rsl <subcomando>`, a partir da raiz do projeto.

Com `src/` fora do caminho de importação: `PYTHONPATH=src python3 -m rsl <subcomando>`.

Este é o único módulo que encerra o processo. Os demais devolvem um código de saída ou
levantam uma exceção tipada (`erros.py`), que é convertida aqui no código correspondente.
"""

import argparse
import json
import sys

from . import erros
from . import tabela_de_comandos as T
from .dominio.esquema import AVALIACAO, CHAVES_PROTOCOLO, DOC, SEMENTES
from .saida import Saida, linha_final, tabela

AJUDA = f"""\
Códigos de saída (todos os subcomandos):
{tabela()}
Quando mais de uma condição ocorre, vale a mais grave: CONFIGURACAO, PROTOCOLO_ILEGIVEL,
DADOS, FONTE_EXTERNA, REPROVADO, PARCIAL. Toda saída diferente de OK termina com uma linha
que nomeia o código; com `--json`, essa linha vai para o stderr, e o stdout fica só com o
objeto legível por máquina.
"""


# Seções da ajuda do topo: cada componente em exatamente uma (conferido pelo autoteste).
SECOES = (
    ("Documentos e projeto", ("documentos", "protocolo", "gramatica", "dados", "projeto",
                              "pendencias", "dependencias", "autoteste", "configuracao",
                              "catalogo")),
    ("Vocabulário e strings", ("termos", "versoes", "strings")),
    ("Sementes", ("sementes",)),
    ("Preparação da busca na base", ("base", "sondagem")),
    ("Execuções e derivação", ("execucoes", "registros", "expressoes", "filtragem",
                               "corpus")),
    ("Medidas da busca", ("cobertura", "recuperacao", "fidelidade", "sensibilidade",
                          "indicadores")),
)


def _secoes():
    """Texto das seções da ajuda do topo."""
    linhas = ["Componentes por seção (`python3 -m rsl <componente> -h` lista as ações):"]
    linhas += [f"  {titulo}: {', '.join(comps)}" for titulo, comps in SECOES]
    return "\n".join(linhas) + "\n\n"


class _Parser(argparse.ArgumentParser):
    """Erro de argumento sai com USO, e a última linha nomeia o código."""

    def error(self, message):
        self.print_usage(sys.stdout)
        print(f"{self.prog}: erro: {message}")
        print(linha_final(Saida.USO))
        raise SystemExit(int(Saida.USO))


def _parser():
    """(parser, {componente: parser do componente}) montado da tabela de comandos."""
    return T.monta(_Parser, __doc__, _secoes() + AJUDA, AJUDA)


def _mensagem(e, ctx):
    if isinstance(e, erros.ConfiguracaoInvalida):
        return f"Configuração inválida — {e}"
    if isinstance(e, erros.ProtocoloInvalido):
        if ctx is None:
            onde = ""
        elif e.documento == SEMENTES:
            onde = f" ({ctx.caminho_sementes})"
        elif e.documento == AVALIACAO:
            onde = f" ({ctx.caminho_avaliacao})"
        else:
            chave = next((c for c in CHAVES_PROTOCOLO if DOC[c] == e.documento), None)
            onde = f" ({ctx.caminhos_do_protocolo[chave]})" if chave else ""
        return f"Protocolo ilegível{onde} — {e}"
    if isinstance(e, erros.DadosInvalidos):
        return f"Dados ausentes ou ilegíveis — {e}"
    if isinstance(e, erros.FonteExterna):
        return f"Fonte externa interrompida — {e}"
    return str(e)


def _fecha(codigo, como_json=False):
    """Imprime a linha final no destino que não corrompe o JSON.

    O código de saída já é o canal de status. Com `--json`, o stdout é reservado ao objeto
    legível por máquina; a linha que nomeia o código vai para o stderr.
    """
    if codigo == Saida.OK:
        return
    print(linha_final(codigo), file=sys.stderr if como_json else sys.stdout)


def main(argv=None):
    ap, grupos = _parser()
    a = ap.parse_args(argv)
    executa = getattr(a, "executa", None)
    if executa is None:
        argv = sys.argv[1:] if argv is None else argv
        grupo = grupos.get(argv[0]) if argv else None
        (grupo or ap).print_help(sys.stdout)
        print(linha_final(Saida.USO))
        return int(Saida.USO)
    from .contexto import Contexto                                  # noqa: PLC0415
    ctx = None
    como_json = bool(getattr(a, "json", False))
    try:
        if executa.contexto:
            ctx = Contexto.carrega(
                copia=bool(getattr(a, "copia", False)),
                saida=(lambda linha: print(linha, file=sys.stderr)) if como_json else print)
        codigo = Saida(executa(ctx, a))
    except erros.ErroRSL as e:
        mensagem = _mensagem(e, ctx)
        if como_json:
            print(json.dumps({"erro": mensagem, "codigo": int(e.codigo)},
                             ensure_ascii=False, indent=2))
        else:
            print(mensagem)
        codigo = e.codigo
    _fecha(codigo, como_json)
    return int(codigo)


if __name__ == "__main__":
    sys.exit(main())
