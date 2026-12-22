"""Ponto de entrada único: `python3 -m rsl <subcomando>`, a partir da raiz do projeto.

Com `src/` fora do caminho de importação: `PYTHONPATH=src python3 -m rsl <subcomando>`.

Este é o único módulo que encerra o processo. Os demais devolvem um código de saída ou
levantam uma exceção tipada (`erros.py`), que é convertida aqui no código correspondente.
"""

import argparse
import contextlib
import sys

from . import erros
from . import saida as S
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


# Seções da ajuda do topo: cada componente na entidade dele (ver `tabela_de_comandos`).


class _Parser(argparse.ArgumentParser):
    """Erro de argumento sai com USO, e a última linha nomeia o código."""

    def error(self, message):
        self.print_usage(sys.stdout)
        print(f"{self.prog}: erro: {message}")
        print(linha_final(Saida.USO))
        raise SystemExit(int(Saida.USO))


def _parser():
    """(parser, {componente: parser do componente}) montado da tabela de comandos."""
    return T.monta(_Parser, __doc__, T.texto_secoes() + AJUDA, AJUDA)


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
    """Imprime o bloco de ações (na REPROVADO) e a linha final no destino que não
    corrompe o JSON.

    O código de saída já é o canal de status. Com `--json`, o stdout é reservado ao objeto
    legível por máquina; a linha que nomeia o código, e não o bloco textual, vai para o
    stderr.
    """
    if codigo == Saida.OK:
        return
    if codigo == Saida.REPROVADO and not como_json:
        for linha in S.bloco_acoes():
            print(linha)
    print(linha_final(codigo), file=sys.stderr if como_json else sys.stdout)


def main(argv=None):
    with S.em_largura(S.LARGURA_PADRAO), S.em_fluxo():
        ap, grupos = _parser()
        a = ap.parse_args(argv)
        executa = getattr(a, "executa", None)
        if executa is None:
            argv = sys.argv[1:] if argv is None else argv
            grupo = grupos.get(argv[0]) if argv else None
            (grupo or ap).print_help(sys.stdout)
            print(linha_final(Saida.USO))
            return int(Saida.USO)
        from .contexto import Contexto                              # noqa: PLC0415
        ctx = None
        comando = getattr(a, "_comando", None)
        como_json = bool(getattr(a, "json", False))
        # `mostrar` e `validar` têm o stdout inteiro reservado ao objeto JSON: a saída
        # incidental de uma função interna vai para o stderr, e o handler entrega o documento
        # por `saida.imprime_json`.
        json_do_comando = bool(como_json and comando is not None
                               and comando.verbo in ("mostrar", "validar"))
        with contextlib.ExitStack() as pilha:
            pilha.enter_context(S.em_acoes())
            pilha.enter_context(S.em_json() if json_do_comando
                                else contextlib.nullcontext())
            try:
                if executa.contexto_de(a):
                    ctx = Contexto.carrega(
                        copia=bool(getattr(a, "copia", False)),
                        saida=(lambda linha: print(linha, file=sys.stderr))
                        if como_json else print)
                    pilha.enter_context(S.em_largura(ctx.config.largura()))
                codigo = Saida(executa(ctx, a))
            except erros.ErroRSL as e:
                mensagem = _mensagem(e, ctx)
                codigo = Saida(e.codigo)
                if isinstance(e, erros.Reprovado):
                    e.relata()
                if codigo == Saida.REPROVADO:
                    S.garante_acao()
                if como_json:
                    S.imprime_json({"erro": mensagem, "codigo": int(e.codigo)})
                else:
                    print(mensagem)
            if codigo == Saida.REPROVADO:
                S.garante_acao()
            _fecha(codigo, como_json)
        return int(codigo)


if __name__ == "__main__":
    sys.exit(main())
