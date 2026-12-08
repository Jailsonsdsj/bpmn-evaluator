"""Aquisição e modelagem do contexto: JSON bruto do Lucidchart + metadados do exercício.

Eleva o contexto de baixo nível (shapes, lines, textAreas, contains) para o ContextoArtefato,
calcula a QoC a partir da própria entrada e carrega o ContextoExercicio de um arquivo versionado.
Tudo determinístico; nenhuma chamada a LLM.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from agents.context.modelo import (
    ContextoArtefato, ContextoExercicio, Elemento, Fluxo, ItemEsperado, PacoteContexto, Piscina, QoC,
)

CLASSES_ANOTACAO = ("AutoGrowTextBlock", "TextBlock", "DefaultTextBlockNew", "TextAnnotation")
CLASSES_FIM_NAO_BPMN = ("UMLEndBlock", "UMLFinalStateBlock")
CLASSES_INICIO_NAO_BPMN = ("UMLStartBlock", "UMLInitialStateBlock")
CLASSES_TAREFA_GENERICAS = ("ProcessBlock",)
CLASSES_GATEWAY_GENERICAS = ("BPMNGateway",)


def _texto(shape: dict[str, Any]) -> str:
    for area in shape.get("textAreas") or []:
        if area.get("label") in ("Placeholder",):
            continue
        txt = str(area.get("text", "")).strip()
        if txt:
            return txt
    return ""


def _itens_lucidchart(raw: dict[str, Any]) -> tuple[list[dict], list[dict]]:
    shapes: list[dict] = []
    lines: list[dict] = []
    for page in raw.get("pages", []) or []:
        items = page.get("items", {}) if isinstance(page, dict) else {}
        if isinstance(items, dict):
            shapes.extend(items.get("shapes", []) or [])
            lines.extend(items.get("lines", []) or [])
    return shapes, lines


def construir_artefato(raw: dict[str, Any]) -> ContextoArtefato:
    shapes, lines = _itens_lucidchart(raw)
    anomalias: list[str] = []

    # 1. Piscinas (contenção por piscina; o formato não informa a raia de cada elemento)
    piscinas: list[Piscina] = []
    piscina_de: dict[str, str] = {}
    for s in shapes:
        if "Pool" not in s.get("class", ""):
            continue
        nome, raias = "", []
        for area in s.get("textAreas") or []:
            lbl, txt = area.get("label", ""), str(area.get("text", "")).strip()
            if lbl == "poolPrimaryTitleKey":
                nome = txt
            elif lbl.startswith("Primary_") and txt:
                raias.append(txt)
        contains = s.get("contains") or {}
        elems = [str(x) for x in contains.get("shapes", []) or []]
        p = Piscina(id=s["id"], nome=nome, raias=raias, elementos=elems,
                    linhas=[str(x) for x in contains.get("lines", []) or []], colapsada=not elems)
        piscinas.append(p)
        for e in elems:
            piscina_de[e] = p.id
        if p.colapsada:
            anomalias.append(f"Piscina '{nome or p.id}' colapsada (caixa-preta, sem elementos internos).")
    ids_piscina = {p.id for p in piscinas}
    linhas_internas = {lid for p in piscinas for lid in p.linhas}

    # 2. Fluxos: sequência dentro de uma piscina; mensagem entre piscinas (ou com piscina colapsada)
    fluxos: list[Fluxo] = []
    for ln in lines:
        a = (ln.get("endpoint1") or {}).get("connectedTo")
        b = (ln.get("endpoint2") or {}).get("connectedTo")
        if not a or not b:
            continue
        rot = next((str(t.get("text", "")).strip() for t in ln.get("textAreas") or [] if str(t.get("text", "")).strip()), "")
        pa = a if a in ids_piscina else piscina_de.get(a)
        pb = b if b in ids_piscina else piscina_de.get(b)
        # Linha listada em contains.lines de uma piscina é interna; linha que toca uma piscina
        # colapsada ou liga elementos de piscinas diferentes é fluxo de mensagem.
        entre_piscinas = a in ids_piscina or b in ids_piscina or bool(pa and pb and pa != pb)
        tipo = "mensagem" if entre_piscinas and ln.get("id") not in linhas_internas else "sequencia"
        fluxos.append(Fluxo(id=str(ln.get("id", "")), origem=a, destino=b, rotulo=rot, tipo=tipo))

    entrada: dict[str, int] = {}
    saida: dict[str, int] = {}
    for f in fluxos:
        if f.tipo == "sequencia":
            saida[f.origem] = saida.get(f.origem, 0) + 1
            entrada[f.destino] = entrada.get(f.destino, 0) + 1

    # 3. Elementos com papel BPMN inferido
    elementos: dict[str, Elemento] = {}
    for s in shapes:
        cls, sid = s.get("class", ""), s.get("id")
        if not sid or "Pool" in cls:
            continue
        rot = _texto(s)
        ent, sai = entrada.get(sid, 0), saida.get(sid, 0)
        inferido = False
        if cls in CLASSES_ANOTACAO:
            papel = "anotacao"
            anomalias.append(f"Texto solto '{rot}' ({cls}): tratado como anotação; sua ligação a um elemento depende de posição.")
        elif cls in CLASSES_TAREFA_GENERICAS or "Task" in cls or "Activity" in cls:
            papel = "tarefa"
        elif "Gateway" in cls:
            papel = "gateway"
        elif "Event" in cls or cls in CLASSES_FIM_NAO_BPMN or cls in CLASSES_INICIO_NAO_BPMN:
            if cls in CLASSES_FIM_NAO_BPMN or cls in CLASSES_INICIO_NAO_BPMN:
                inferido = True
                anomalias.append(f"Elemento {sid} usa classe fora da notação BPMN ({cls}); tratado como evento provável.")
            if ent == 0 and sai > 0:
                papel = "evento_inicio"
            elif sai == 0 and ent > 0:
                papel = "evento_fim"
            elif ent > 0 and sai > 0:
                papel = "evento_intermediario"
            else:
                papel = "evento_isolado"
        else:
            papel = "outro"
        elementos[sid] = Elemento(id=sid, classe=cls, rotulo=rot, papel=papel, piscina=piscina_de.get(sid),
                                  entrada=ent, saida=sai, papel_inferido=inferido)

    return ContextoArtefato(ferramenta=str(raw.get("product", "desconhecida")), piscinas=piscinas,
                            elementos=elementos, fluxos=fluxos, anomalias=anomalias)


def calcular_qoc(raw: dict[str, Any], artefato: ContextoArtefato) -> QoC:
    shapes, _ = _itens_lucidchart(raw)
    chaves_posicao = ("boundingBox", "position", "x", "y", "bounds")
    tem_posicao = any(any(k in s for k in chaves_posicao) for s in shapes)
    tem_raia = any(any(k in s for k in ("lane", "laneId", "parentLane")) for s in shapes)
    tarefas = [s for s in shapes if s.get("id") in artefato.elementos and artefato.elementos[s["id"]].papel == "tarefa"]
    gateways = [s for s in shapes if s.get("id") in artefato.elementos and artefato.elementos[s["id"]].papel == "gateway"]
    sub_tarefa = any(s.get("class") not in CLASSES_TAREFA_GENERICAS or s.get("customData") for s in tarefas)
    sub_gateway = any(s.get("class") not in CLASSES_GATEWAY_GENERICAS or s.get("customData") for s in gateways)
    tipo_fluxo = any(p.linhas for p in artefato.piscinas) or len(artefato.piscinas) <= 1
    alertas = []
    if not tem_posicao:
        alertas.append("Sem coordenadas: cruzamento de linhas, ordem dos atores, orientação e disposição são inobserváveis.")
    if not tem_raia:
        alertas.append("Contenção só por piscina: a raia de cada elemento é inobservável.")
    if not sub_tarefa:
        alertas.append("Classe de tarefa genérica: o tipo da tarefa (usuário, serviço etc.) é inobservável.")
    if gateways and not sub_gateway:
        alertas.append("Classe de gateway genérica: o tipo do gateway (exclusivo, paralelo etc.) é inobservável.")
    return QoC(tem_posicao=tem_posicao, tem_raia_por_elemento=tem_raia, tem_subtipo_tarefa=sub_tarefa,
               tem_subtipo_gateway=sub_gateway, tem_tipo_de_fluxo=tipo_fluxo, alertas=alertas)


def _itens(lista: list[dict[str, Any]] | None) -> list[ItemEsperado]:
    return [ItemEsperado(nome=i["nome"], termos=i.get("termos", []), papel=i.get("papel")) for i in lista or []]


def carregar_exercicio(caminho: str | Path) -> ContextoExercicio:
    d = json.loads(Path(caminho).read_text(encoding="utf-8"))
    return ContextoExercicio(
        id_exercicio=d["id_exercicio"], processo=d["processo"], termos_processo=d.get("termos_processo", []),
        tipos_elemento_esperados=d.get("tipos_elemento_esperados", []),
        atividades=_itens(d.get("atividades")), atores=_itens(d.get("atores")), eventos=_itens(d.get("eventos")),
        decisoes=_itens(d.get("decisoes")), objetos=_itens(d.get("objetos")), fonte=d.get("fonte", ""),
    )


def construir_pacote(raw: dict[str, Any], exercicio: ContextoExercicio | None) -> PacoteContexto:
    artefato = construir_artefato(raw)
    return PacoteContexto(exercicio=exercicio, artefato=artefato, qoc=calcular_qoc(raw, artefato))
