#!/usr/bin/env python3
"""Gera resultados.md com as tabelas antes × depois a partir das pastas de execução.

Uso: python3 comparar.py
Condições (pastas em avaliacao/):
  antes/                  execuções de referência do relatório TALP1 (claude-sonnet-4-5, sem contexto)
  sem_contexto/           reexecução sem o módulo (claude-sonnet-5-5)
  com_contexto/           execução com o módulo (claude-sonnet-5-5)
"""
import json
from pathlib import Path

from metricas import resumo

AQUI = Path(__file__).resolve().parent
CONDICOES = [("antes", "Referência TALP1 (sonnet-4-5, sem contexto)"),
             ("sem_contexto", "Sem contexto (sonnet-5-5)"),
             ("com_contexto", "Com contexto (sonnet-5-5)")]


def fmt_pct(x):
    return f"{x * 100:.0f}%"


def main():
    res = {}
    for pasta, _ in CONDICOES:
        if not (AQUI / pasta).exists():
            continue
        for d in ("OK", "NOTOK"):
            r = resumo(AQUI / pasta, d, pasta)
            res[(pasta, d)] = r
            (AQUI / pasta / f"metricas_{d}.json").write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
    conds = [(p, n) for p, n in CONDICOES if (p, "OK") in res]
    out = ["# Resultados antes × depois", "",
           "Gerado por `comparar.py` a partir das execuções salvas e de `gabarito.csv`. Médias sobre as execuções de cada condição.", ""]
    for d in ("OK", "NOTOK"):
        out += [f"## Diagrama {d}", "", "| Indicador | " + " | ".join(n for _, n in conds) + " |",
                "| --- | " + " | ".join("---" for _ in conds) + " |"]
        linhas = [
            ("Execuções", lambda r: str(r["execucoes"])),
            ("Consistência de status entre execuções", lambda r: r["consistencia_status"]),
            ("Acurácia de status vs. gabarito", lambda r: f"{fmt_pct(r['acuracia_media'])} ({r['acertos_medios']}/38)"),
            ("Acertos em critérios estruturais", lambda r: r["acuracia_por_tipo"]["estrutural"]),
            ("Acertos em critérios semiestruturais", lambda r: r["acuracia_por_tipo"]["semi_estrutural"]),
            ("Acertos em critérios interpretativos", lambda r: r["acuracia_por_tipo"]["interpretativo"]),
            ("Falsos erros (média)", lambda r: str(r["falsos_erros_medios"])),
            ("Erros reais detectados (média)", lambda r: f"{r['erros_detectados_medios']} de {r['erros_reais']}" if r["erros_reais"] else "—"),
            ("Erros reais só sinalizados (média)", lambda r: f"{r['erros_so_sinalizados_medios']} de {r['erros_reais']}" if r["erros_reais"] else "—"),
            ("Erros reais perdidos (média)", lambda r: f"{r['erros_perdidos_medios']} de {r['erros_reais']}" if r["erros_reais"] else "—"),
            ("Critérios não avaliados (média)", lambda r: str(r["nao_avaliado_medio"])),
            ("Itens sinalizados para revisão (média)", lambda r: str(r["sinalizados_medios"])),
            ("Sinalizados sem erro real (média)", lambda r: str(r["sinalizados_sem_erro_real_medios"])),
            ("Amplitude máxima de confiança entre execuções", lambda r: str(r["amplitude_max_confianca"])),
            ("Nota final por execução", lambda r: ", ".join("—" if n is None else f"{n:.1f}" for n in r["notas"])),
        ]
        for rot, f in linhas:
            out.append(f"| {rot} | " + " | ".join(f(res[(p, d)]) for p, _ in conds) + " |")
        out += ["", f"### Critérios que mudaram ou divergem do gabarito ({d})", "",
                "| Critério | Tipo | Gabarito | " + " | ".join(f"{n} (status · sinalizado)" for _, n in conds) + " |",
                "| --- | --- | --- | " + " | ".join("---" for _ in conds) + " |"]
        for c, v in res[(conds[0][0], d)]["por_criterio"].items():
            vals = [res[(p, d)]["por_criterio"][c] for p, _ in conds]
            if all(x["status"] == v["humano"] and not x["sinalizado_em"] for x in vals) and len({x["status"] for x in vals}) == 1:
                continue
            cel = [f"{x['status']}{'*' if x['status_varia'] else ''} · {x['sinalizado_em']}/{res[(p, d)]['execucoes']}"
                   for x, (p, _) in zip(vals, conds)]
            out.append(f"| {c} | {v['tipo']} | {v['humano']} | " + " | ".join(cel) + " |")
        out += ["", "`*` status variou entre execuções (mostra o mais frequente).", ""]
    (AQUI / "resultados.md").write_text("\n".join(out), encoding="utf-8")
    print("\n".join(out))


if __name__ == "__main__":
    main()
