"""Testes do módulo de modelo de contexto (sem rede, sem LLM)."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from agents.agent1_analyst.agent import Agent1Analyst
from agents.agent2_evaluator.evaluator import build_context_section
from agents.context import avaliar, carregar_exercicio, construir_pacote

ROOT = Path(__file__).resolve().parents[2]
DATASET = ROOT / "evaluation" / "dataset"
EXERCICIO = DATASET / "contexto" / "P1.json"
CHECKLIST = DATASET / "Checklist.csv"
ENUNCIADO = DATASET / "P1-Instruções.txt"


def _raw(nome: str) -> dict:
    return json.loads((DATASET / nome).read_text(encoding="utf-8"))


def _pacote(nome: str):
    return construir_pacote(_raw(nome), carregar_exercicio(EXERCICIO))


def _status(nome: str, contexto: bool) -> dict[str, str]:
    ag = Agent1Analyst(usar_contexto=contexto, exercicio_path=EXERCICIO)
    ev = ag.run_from_files(DATASET / nome, CHECKLIST, ENUNCIADO)
    import csv
    codigos = [r["Código"] for r in csv.DictReader(CHECKLIST.open(encoding="utf-8"))]
    return dict(zip(codigos, (e.status for e in ev)))


# --- aquisição e QoC -------------------------------------------------------------------

def test_qoc_lucidchart_sem_posicao_nem_raia_por_elemento():
    p = _pacote("P1-OK_1.json")
    assert not p.qoc.tem_posicao
    assert not p.qoc.tem_raia_por_elemento
    assert not p.qoc.tem_subtipo_gateway
    assert p.qoc.alertas


def test_artefato_classifica_papeis_por_fluxo_de_sequencia():
    a = _pacote("P1-OK_1.json").artefato
    assert len(a.por_papel("evento_inicio")) == 1
    assert len(a.por_papel("gateway")) == 2
    assert all(f.tipo == "sequencia" for f in a.fluxos)


# --- RC1 observabilidade ---------------------------------------------------------------

@pytest.mark.parametrize("codigo", ["L1", "L2", "L3", "SI15", "SE4", "SI9", "SI10"])
def test_rc1_criterios_inobservaveis(codigo):
    r = avaliar(codigo, _pacote("P1-OK_1.json"))
    assert r.status == "nao_avaliado" and r.regra == "RC1"


# --- RC5 contexto do exercício -----------------------------------------------------------

def test_rc5_p4_nao_aplicavel_quando_exercicio_nao_pede_objetos():
    assert avaliar("P4", _pacote("P1-OK_1.json")).status == "nao_aplicavel"


def test_rc5_p1_compara_atividades_esperadas():
    assert avaliar("P1", _pacote("P1-OK_1.json")).status == "cumprido"


def test_rc5_bp6_piscina_sem_nome_e_erro_observado():
    assert avaliar("BP6", _pacote("P1-NOTOK_1.json")).status == "nao_cumprido"
    assert avaliar("BP6", _pacote("P1-OK_1.json")).status == "cumprido"


def test_rc5_si11_evento_esperado_modelado_como_tarefa():
    r = avaliar("SI11", _pacote("P1-NOTOK_1.json"))
    assert r.status == "nao_cumprido" and "Candidato eliminado" in r.observacao
    assert avaliar("SI11", _pacote("P1-OK_1.json")).status == "cumprido"


def test_rc5_se3_tarefa_que_nao_e_acao():
    assert avaliar("SE3", _pacote("P1-NOTOK_1.json")).status == "nao_cumprido"
    assert avaliar("SE3", _pacote("P1-OK_1.json")).status == "cumprido"


def test_rc5_sem_exercicio_nao_decide():
    p = construir_pacote(_raw("P1-OK_1.json"), None)
    assert avaliar("P1", p) is None


# --- RC6 caminhos ----------------------------------------------------------------------

def test_rc6_ok():
    p = _pacote("P1-OK_1.json")
    for codigo in ("SI6", "SI7", "BP3", "L4"):
        assert avaliar(codigo, p).status == "cumprido", codigo


def test_rc6_notok_detecta_erros_de_caminho():
    p = _pacote("P1-NOTOK_1.json")
    for codigo in ("SI6", "SI7", "L4"):
        assert avaliar(codigo, p).status == "nao_cumprido", codigo
    assert avaliar("BP3", p).status == "cumprido"


# --- RC2, RC3, RC4 em diagrama sintético ------------------------------------------------

def _sintetico() -> dict:
    def sh(i, cls, txt=""):
        return {"id": i, "class": cls, "textAreas": [{"label": "Text", "text": txt}] if txt else []}

    def ln(i, a, b):
        return {"id": i, "endpoint1": {"connectedTo": a}, "endpoint2": {"connectedTo": b}, "textAreas": []}

    shapes = [
        sh("s", "BPMNEvent", "Necessidade de contratação"),
        sh("t1", "ProcessBlock", "Enviar oferta"),
        sh("e", "KNBPMNEventBlock", "Resposta recebida"),
        sh("fim", "UMLEndBlock"),
        sh("txt", "AutoGrowTextBlock", "Funcionário integrado"),
        {"id": "P", "class": "BPMNAdvancedPoolBlock",
         "textAreas": [{"label": "poolPrimaryTitleKey", "text": "Processo de contratação"},
                       {"label": "Primary_0", "text": "Recursos Humanos"}],
         "contains": {"shapes": ["s", "t1", "e", "fim", "txt"], "lines": ["l1", "l2", "l3"]}},
        {"id": "C", "class": "BPMNAdvancedPoolBlock",
         "textAreas": [{"label": "poolPrimaryTitleKey", "text": "Candidato"}],
         "contains": {"shapes": [], "lines": []}},
    ]
    lines = [ln("l1", "s", "t1"), ln("l2", "t1", "e"), ln("l3", "e", "fim"),
             ln("m1", "t1", "C"), ln("m2", "C", "e")]
    return {"product": "lucidchart", "pages": [{"items": {"shapes": shapes, "lines": lines}}]}


def test_rc2_rc3_rc4_sintetico():
    p = construir_pacote(_sintetico(), None)
    a = p.artefato
    assert [x.nome for x in a.piscinas if x.colapsada] == ["Candidato"]
    assert sum(f.tipo == "mensagem" for f in a.fluxos) == 2
    assert a.elementos["fim"].papel == "evento_fim" and a.elementos["fim"].papel_inferido
    assert a.elementos["txt"].papel == "anotacao"
    assert a.elementos["t1"].saida == 1  # o fluxo de mensagem não conta como saída de sequência
    assert avaliar("SI2", p).status == "cumprido"
    assert avaliar("L4", p).status == "cumprido"


def test_agente1_sintetico_sem_falsos_erros_com_contexto(tmp_path):
    caminho = tmp_path / "sint.json"
    caminho.write_text(json.dumps(_sintetico()), encoding="utf-8")
    import csv
    codigos = [r["Código"] for r in csv.DictReader(CHECKLIST.open(encoding="utf-8"))]
    antes = dict(zip(codigos, (e.status for e in Agent1Analyst().run_from_files(caminho, CHECKLIST))))
    depois = dict(zip(codigos, (e.status for e in Agent1Analyst(usar_contexto=True).run_from_files(caminho, CHECKLIST))))
    for codigo in ("SI4", "SI5", "SI6", "SE2"):
        assert antes[codigo] == "nao_cumprido", codigo   # falso erro sem contexto
        assert depois[codigo] == "cumprido", codigo      # resolvido pelo contexto


# --- integração --------------------------------------------------------------------------

def test_contexto_desligado_reproduz_linha_de_base():
    # Status da linha de base (cb205fa) nos critérios que o contexto muda.
    ok, notok = _status("P1-OK_1.json", False), _status("P1-NOTOK_1.json", False)
    assert (ok["BP3"], ok["SI7"], ok["P4"], ok["SI9"]) == ("nao_cumprido", "nao_aplicavel", "nao_avaliado", "cumprido")
    assert (notok["SI6"], notok["L4"], notok["SE3"], notok["BP6"]) == ("cumprido", "cumprido", "cumprido", "nao_avaliado")
    assert Agent1Analyst().usar_contexto is False


def test_contexto_ligado_marca_origem_na_observacao():
    ag = Agent1Analyst(usar_contexto=True, exercicio_path=EXERCICIO)
    ev = ag.run_from_files(DATASET / "P1-NOTOK_1.json", CHECKLIST, ENUNCIADO)
    assert any("[Modelo de contexto" in (e.observation or "") for e in ev)
    assert ag.pacote is not None


def test_secao_de_contexto_do_agente2():
    resumo = _pacote("P1-OK_1.json").resumo()
    texto = build_context_section(resumo)
    assert "CONTEXT MODEL" in texto and "qoc" in texto
