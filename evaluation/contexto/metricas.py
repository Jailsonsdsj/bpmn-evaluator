#!/usr/bin/env python3
"""Métricas das execuções do bpmn-evaluator contra o gabarito humano.

Uso:
  python3 metricas.py <pasta_de_execucoes> <OK|NOTOK> [--rotulo antes] [--json saida.json]

A pasta contém, por execução, um BPMNAssessment*.json e um BPMNFeedback*.json cujo nome
termina com o diagrama (ex.: "BPMNAssessment - Ex1_OK.json"). O gabarito é gabarito.csv
(coluna status_humano das planilhas "Análise dos outputs", feitas pelo autor).
"""
import argparse, csv, json, re, statistics
from collections import Counter, defaultdict
from pathlib import Path

AQUI = Path(__file__).resolve().parent
CHECKLIST = AQUI.parent / "dataset" / "Checklist.csv"
GABARITO = AQUI / "gabarito.csv"
CATEG = {"sintaxe": "syntax", "proposta": "proposal", "semântica": "semantics", "semantica": "semantics",
         "boas": "best_practices", "legibilidade": "readability", "modelagem": "proposal"}


def mapa_codigos():
    """criterion_id do protótipo (syntax_1, ...) -> código do checklist (SI1, ...), pela ordem no CSV."""
    mapa, cat, cont = {}, None, Counter()
    with CHECKLIST.open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row["Categoria"].strip():
                cat = CATEG[row["Categoria"].strip().split()[0].lower()]
            cont[cat] += 1
            mapa[f"{cat}_{cont[cat]}"] = row["Código"].strip()
    return mapa


def gabarito(diagrama):
    with GABARITO.open(encoding="utf-8") as f:
        return {r["codigo"]: (r["status_humano"], r["tipo_avaliacao"]) for r in csv.DictReader(f) if r["diagrama"] == diagrama}


def carregar(pasta, diagrama):
    sufixo = re.compile(rf"_{diagrama}\.json$", re.I)
    runs = []
    for a in sorted(Path(pasta).glob("BPMNAssessment*.json")):
        if not sufixo.search(a.name):
            continue
        fb = next((f for f in Path(pasta).glob("BPMNFeedback*.json")
                   if f.name.lower().replace("bpmnfeedback", "") == a.name.lower().replace("bpmnassessment", "")), None)
        runs.append((a.name, json.loads(a.read_text(encoding="utf-8")),
                     json.loads(fb.read_text(encoding="utf-8")) if fb else None))
    return runs


def metricas_execucao(assess, feedback, gab, cod):
    itens = {cod[i["criterion_id"]]: i for i in assess["assessments"]}
    m = Counter()
    por_tipo = defaultdict(lambda: [0, 0])
    for c, (humano, tipo) in gab.items():
        it = itens[c]
        st, flag = it["status"], bool(it.get("flag_review"))
        acerto = st == humano
        m["acertos"] += acerto
        por_tipo[tipo][0] += acerto
        por_tipo[tipo][1] += 1
        m["sinalizados"] += flag
        m["nao_avaliado"] += st == "nao_avaliado"
        if humano == "nao_cumprido":
            m["erros_reais"] += 1
            if st == "nao_cumprido":
                m["erros_detectados"] += 1
            elif flag:
                m["erros_so_sinalizados"] += 1
            else:
                m["erros_perdidos"] += 1
        else:
            if st == "nao_cumprido":
                m["falsos_erros"] += 1
            if flag:
                m["sinalizados_sem_erro_real"] += 1
    m["total"] = len(gab)
    nota = feedback.get("final_grade") if feedback else None
    return m, {t: tuple(v) for t, v in por_tipo.items()}, nota, itens


def resumo(pasta, diagrama, rotulo):
    cod, gab = mapa_codigos(), gabarito(diagrama)
    runs = carregar(pasta, diagrama)
    if not runs:
        raise SystemExit(f"Nenhuma execução de {diagrama} em {pasta}")
    por_exec, tipos_exec, notas, status_por_crit, conf_por_crit, itens_ultimo = [], [], [], defaultdict(list), defaultdict(list), None
    for nome, a, fb in runs:
        m, tipos, nota, itens = metricas_execucao(a, fb, gab, cod)
        por_exec.append(m); tipos_exec.append(tipos); notas.append(nota)
        for c, it in itens.items():
            status_por_crit[c].append(it["status"])
            conf_por_crit[c].append(float(it.get("confidence") or 0))
        itens_ultimo = itens
    consistentes = sum(len(set(v)) == 1 for v in status_por_crit.values())
    amplitude = max(max(v) - min(v) for v in conf_por_crit.values())
    med = lambda k: statistics.mean(m[k] for m in por_exec)
    out = {
        "rotulo": rotulo, "diagrama": diagrama, "execucoes": len(runs),
        "consistencia_status": f"{consistentes}/{len(gab)}",
        "amplitude_max_confianca": round(amplitude, 2),
        "acuracia_media": round(med("acertos") / len(gab), 3),
        "acertos_medios": round(med("acertos"), 1),
        "acuracia_por_tipo": {t: f"{round(statistics.mean(te[t][0] for te in tipos_exec), 1)}/{tipos_exec[0][t][1]}"
                              for t in tipos_exec[0]},
        "falsos_erros_medios": round(med("falsos_erros"), 1),
        "erros_reais": por_exec[0]["erros_reais"],
        "erros_detectados_medios": round(med("erros_detectados"), 1),
        "erros_so_sinalizados_medios": round(med("erros_so_sinalizados"), 1),
        "erros_perdidos_medios": round(med("erros_perdidos"), 1),
        "nao_avaliado_medio": round(med("nao_avaliado"), 1),
        "sinalizados_medios": round(med("sinalizados"), 1),
        "sinalizados_sem_erro_real_medios": round(med("sinalizados_sem_erro_real"), 1),
        "notas": notas,
        "por_criterio": {c: {"humano": gab[c][0], "tipo": gab[c][1],
                             "status": Counter(status_por_crit[c]).most_common(1)[0][0],
                             "status_varia": len(set(status_por_crit[c])) > 1,
                             "conf_media": round(statistics.mean(conf_por_crit[c]), 2),
                             "sinalizado_em": sum(1 for _, a, _ in runs for i in a["assessments"]
                                                  if cod[i["criterion_id"]] == c and i.get("flag_review"))}
                         for c in gab},
    }
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pasta"); ap.add_argument("diagrama", choices=["OK", "NOTOK"])
    ap.add_argument("--rotulo", default=""); ap.add_argument("--json")
    a = ap.parse_args()
    r = resumo(a.pasta, a.diagrama, a.rotulo)
    if a.json:
        Path(a.json).write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
    for k, v in r.items():
        if k != "por_criterio":
            print(f"{k}: {v}")


if __name__ == "__main__":
    main()
