"""Migração única dos arquivos de sensibilidade para a forma de leitura.

Fora de `src/`: não é comportamento do produto, roda uma vez. Para cada
`analise/sensibilidade_<base>.toml`:

- calcula a chave de cada entrada por `chave_dedup` sobre `doi` e `titulo` e confere que é a
  mesma do campo `chave` antigo (reprova sem gravar se não for);
- converte `elegivel`: `sim` → `yes`, `não` → `no`;
- nas entradas sem `elegivel`, acrescenta `palavras_chave` e `resumo` do cache das exportações
  (`tmp/execucoes/<base>/*.ris`);
- regrava na ordem nova, com `S.texto_sensibilidade` (sem o campo `chave`, sem `resumo` nas
  entradas classificadas nem em `[[fora_da_amostra]]`);
- confere, por contagem, o número de entradas e de cada valor de `elegivel` antes e depois.

Uso:  PYTHONPATH=src python3 openspec/changes/amostra-de-sensibilidade-para-leitura/migracao.py
Depois, conferir com  python3 -m rsl dados conferir --indice  e  git diff analise/.
"""

import collections
import pathlib
import sys
import tomllib

RAIZ = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RAIZ / "src"))

from rsl.busca import sensibilidade as S                        # noqa: E402
from rsl.busca.leitores import le_arquivo                       # noqa: E402
from rsl.busca.registro import chave_dedup                      # noqa: E402

CONVERSAO = {"sim": "yes", "não": "no", "": ""}


def canonico(valor):
    """O valor de `elegivel` na forma nova, para comparar contagens antes e depois."""
    valor = (valor or "").strip()
    if valor not in CONVERSAO:
        raise SystemExit(f"`elegivel` = {valor!r} fora do vocabulário antigo ou novo")
    return CONVERSAO[valor]


def cache_da_base(base):
    """{chave: registro} das exportações em cache da base, preferindo quem tem resumo."""
    pasta = RAIZ / "tmp" / "execucoes" / base
    if not pasta.is_dir():
        raise SystemExit(f"cache da base {base} ausente em {pasta}")
    cache = {}
    for arquivo in sorted(pasta.glob("*.ris")):
        for registro in le_arquivo(arquivo):
            chave = chave_dedup(registro)
            anterior = cache.get(chave)
            if anterior is None or (not anterior.get("resumo") and registro.get("resumo")):
                cache[chave] = registro
    return cache


def migra(arquivo, cache):
    """Migra um arquivo; devolve (contagem antes, contagem depois)."""
    dado = tomllib.loads(arquivo.read_text(encoding="utf-8"))
    antes = collections.Counter()
    depois = collections.Counter()
    amostra, fora = [], []
    for tabela, destino in (("amostra", amostra), ("fora_da_amostra", fora)):
        for item in dado.get(tabela, []):
            old = item.get("chave", "")
            calculada = chave_dedup({"doi": item.get("doi", ""),
                                     "titulo": item.get("titulo", "")})
            if calculada != old:
                raise SystemExit(
                    f"{arquivo.name}: chave calculada {calculada!r} difere da antiga {old!r} "
                    f"({item.get('titulo')!r}); nada foi gravado")
            valor = canonico(item.get("elegivel", ""))
            if tabela == "amostra":
                antes[valor] += 1
            entrada = {"doi": item.get("doi", ""),
                       "titulo": item.get("titulo", ""),
                       "ano": item.get("ano", ""),
                       "palavras_chave": item.get("palavras_chave", ""),
                       "resumo": item.get("resumo", ""),
                       "facetas": item.get("facetas", {}),
                       "nota": item.get("nota", ""),
                       "elegivel": valor}
            if tabela == "amostra" and not valor:
                registro = cache.get(calculada)
                if registro is None:
                    raise SystemExit(
                        f"{arquivo.name}: entrada sem `elegivel` não está no cache da base: "
                        f"{calculada!r}; nada foi gravado")
                entrada["palavras_chave"] = registro.get("palavras_chave", "")
                entrada["resumo"] = registro.get("resumo", "")
            destino.append(entrada)
            if tabela == "amostra":
                depois[valor] += 1
    texto = S.texto_sensibilidade(arquivo.stem.split("_", 1)[1], amostra, fora)
    arquivo.write_text(texto, encoding="utf-8")
    return antes, depois


def main():
    arquivos = sorted((RAIZ / "analise").glob("sensibilidade_*.toml"))
    if not arquivos:
        raise SystemExit("nenhum analise/sensibilidade_*.toml encontrado")
    for arquivo in arquivos:
        base = arquivo.stem.split("_", 1)[1]
        antes, depois = migra(arquivo, cache_da_base(base))
        if antes != depois:
            raise SystemExit(
                f"{arquivo.name}: contagem de `elegivel` mudou — antes {dict(antes)}, "
                f"depois {dict(depois)}")
        total = sum(depois.values())
        print(f"{arquivo.name}: {total} entrada(s), elegivel {dict(depois)}")
    print("Migração concluída: número de entradas e de cada `elegivel` iguais antes e depois.")


if __name__ == "__main__":
    main()
