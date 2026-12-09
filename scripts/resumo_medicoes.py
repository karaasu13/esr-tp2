"""Junta numa só tabela as medições com e sem overlay (logs/medicoes/cenarioN-<modo>-<K>cli/).

    python3 scripts/resumo_medicoes.py        # cenário 3
    python3 scripts/resumo_medicoes.py 2

Uma linha por cliente de cada medição: débito médio na eth0 do S1, quantas cópias do vídeo o S1
envia (sem overlay, uma por cliente; com overlay, os destinos do fluxo no S1), atraso médio e p95,
jitter, frames/s e tempo até ao 1.º frame. Lê o que o scripts/arrancar_cenario.sh --medir deixou
(analise.txt, S1-debito.log e, com overlay, os logs dos nós). Serve para o print das tabelas do
relatório, sem ter de repetir as medições.
"""
from __future__ import annotations

import re
import sys
import time
from pathlib import Path

PASTA = Path(__file__).resolve().parent.parent / "logs" / "medicoes"

R_PASTA = re.compile(r"^cenario(\d+)-(direto|overlay)-(\d+)cli$")
R_CSV = re.compile(r"^== .*/(C\d+)\.csv$")
R_ATRASO = re.compile(r"atraso \(ms\): médio ([\d.]+) · mediana [\d.]+ · p95 ([\d.]+)")
R_JITTER = re.compile(r"jitter \(RFC 3550\): ([\d.]+) ms")
R_FPS = re.compile(r"débito: \d+ kbit/s · ([\d.]+) frames/s")
R_PRIMEIRO = re.compile(r"1\.º frame: ([\d.]+) s")
R_S1 = re.compile(r"média em [\d.]+ s: tx ([\d.]+) kbit/s")
R_REGISTO = re.compile(r"\[(\d+)\] registo aceite")
R_FLUXO = re.compile(r"\[(\d+)\] fluxo \((\d+), \d+\): pai=None .*destinos=(.*?) ativo=True")


def clientes(analise: Path) -> list[dict]:
    """Uma entrada por cliente, com o que o analise.txt diz dele."""
    saida = []
    for linha in analise.read_text(encoding="utf-8").splitlines():
        if (m := R_CSV.match(linha.strip())):
            saida.append({"cliente": m.group(1)})
        elif saida and (m := R_ATRASO.search(linha)):
            saida[-1]["atraso"], saida[-1]["p95"] = m.groups()
        elif saida and (m := R_JITTER.search(linha)):
            saida[-1]["jitter"] = m.group(1)
        elif saida and (m := R_FPS.search(linha)):
            saida[-1]["fps"] = m.group(1)
        elif saida and (m := R_PRIMEIRO.search(linha)):
            saida[-1]["primeiro"] = m.group(1)
    return saida


def debito_s1(pasta: Path) -> str:
    ficheiro = pasta / "S1-debito.log"
    if not ficheiro.exists():
        return "?"
    medias = [m.group(1) for linha in ficheiro.read_text(encoding="utf-8").splitlines()
              if (m := R_S1.search(linha))]
    return medias[-1] if medias else "?"


def copias_overlay(pasta: Path) -> str:
    """Destinos do fluxo no S1 (o último que escreveu), com os nomes dos nós."""
    nomes = {}
    for log in pasta.glob("*.log"):
        if (m := R_REGISTO.search(log.read_text(encoding="utf-8", errors="replace"))):
            nomes[m.group(1)] = log.stem
    s1 = pasta / "S1.log"
    if not s1.exists():
        return "?"
    destinos = None
    for linha in s1.read_text(encoding="utf-8", errors="replace").splitlines():
        if (m := R_FLUXO.search(linha)) and m.group(1) == m.group(2):
            destinos = [d.strip() for d in m.group(3).split(",")]
    if not destinos:
        return "?"
    return f"{len(destinos)} ({', '.join(nomes.get(d, d) for d in destinos)})"


def main() -> None:
    cenario = sys.argv[1] if len(sys.argv) > 1 else "3"
    pastas = []
    for pasta in PASTA.glob(f"cenario{cenario}-*cli"):
        if (m := R_PASTA.match(pasta.name)) and (pasta / "analise.txt").exists():
            pastas.append((m.group(2) != "direto", int(m.group(3)), m.group(2), pasta))
    if not pastas:
        sys.exit(f"sem medições do cenário {cenario} em {PASTA}")
    cab = ["Modo", "Clientes", "Medido às", "S1 envia (kbit/s)", "Cópias do S1", "Cliente",
           "Atraso médio (ms)", "p95 (ms)", "Jitter (ms)", "Frames/s", "1.º frame (s)"]
    linhas = []
    for _overlay, k, modo, pasta in sorted(pastas):
        quando = time.strftime("%d/%m %H:%M", time.localtime((pasta / "analise.txt").stat().st_mtime))
        copias = str(k) if modo == "direto" else copias_overlay(pasta)
        for i, c in enumerate(clientes(pasta / "analise.txt")):
            comum = [modo, str(k), quando, debito_s1(pasta), copias] if i == 0 else [""] * 5
            linhas.append(comum + [c["cliente"], c.get("atraso", "?"), c.get("p95", "?"),
                                   c.get("jitter", "?"), c.get("fps", "?"), c.get("primeiro", "?")])
    larguras = [max(len(x[i]) for x in [cab] + linhas) for i in range(len(cab))]
    print(f"Medições do cenário {cenario} ({PASTA})")
    print("  ".join(t.ljust(w) for t, w in zip(cab, larguras)))
    for linha in linhas:
        if linha[0]:
            print("  ".join("─" * w for w in larguras))
        print("  ".join(t.ljust(w) for t, w in zip(linha, larguras)))


if __name__ == "__main__":
    main()
