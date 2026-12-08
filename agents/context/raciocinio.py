"""Raciocínio sobre o contexto: regras determinísticas que decidem o status de critérios.

Cada regra devolve um Resultado (status, observação, regra) ou None quando não se aplica,
deixando o critério para o caminho original do Agente 1. Nenhuma regra decide pontuação.

Regras (ver docs/CONTEXT.md e o relatório da disciplina Contexto Computacional):
  RC1  observabilidade (QoC): critério que depende de propriedade ausente na entrada -> nao_avaliado
  RC2  piscina colapsada é caixa-preta (aplicada na visão estrutural, ver visao_estrutural)
  RC3  tipo do fluxo: mensagem entre piscinas não conta como fluxo de sequência
  RC4  classe não BPMN: UMLEndBlock vira evento provável; texto solto vira anotação
  RC5  contexto do exercício: P1-P5, BP6, SI11, SE3 comparados com os metadados do exercício
  RC6  contexto de caminhos do artefato: SI6, SI7, BP3, L4 avaliados sobre o grafo de sequência
"""
from __future__ import annotations

import unicodedata
from dataclasses import dataclass
from typing import Any

from agents.context.modelo import ContextoArtefato, ItemEsperado, PacoteContexto

# Critério -> propriedade da entrada de que depende (RC1)
DEPENDENCIA_QOC = {
    "L1": ("posicao", "cruzamento de linhas depende das coordenadas"),
    "L2": ("posicao", "a ordem dos atores depende das coordenadas"),
    "L3": ("posicao", "a orientação do fluxo depende das coordenadas"),
    "L5": ("posicao", "a disposição de tarefas e gateways depende das coordenadas"),
    "BP9": ("posicao", "a padronização da posição dos rótulos depende das coordenadas"),
    "SI15": ("raia_por_elemento", "a distribuição das atividades por raia depende da raia de cada elemento"),
    "SE4": ("raia_por_elemento", "a raia de cada tarefa não é informada pela entrada"),
    "SI9": ("subtipo_tarefa", "o tipo da tarefa não é informado pela classe genérica"),
    "SI10": ("subtipo_gateway", "o tipo do gateway não é informado pela classe genérica"),
}

PALAVRAS_VAZIAS = {"de", "da", "do", "das", "dos", "e", "o", "a", "os", "as", "em", "no", "na", "para", "com", "ao", "aos", "um", "uma"}
INFINITIVO = ("ar", "er", "ir", "or", "ôr")


@dataclass
class Resultado:
    status: str
    observacao: str
    regra: str
    elemento: str = "diagrama"


def _norm(txt: str) -> list[str]:
    t = unicodedata.normalize("NFKD", txt.lower())
    t = "".join(c for c in t if not unicodedata.combining(c))
    return [w for w in "".join(c if c.isalnum() else " " for c in t).split() if w not in PALAVRAS_VAZIAS]


def casa(rotulo: str, item: ItemEsperado) -> bool:
    """O rótulo atende a alguma alternativa de radicais do item esperado?"""
    toks = _norm(rotulo)
    return any(all(any(t.startswith(r) for t in toks) for r in alt) for alt in item.termos)


def _nome(a: ContextoArtefato, eid: str) -> str:
    e = a.elementos.get(eid)
    return f"'{e.rotulo}'" if e and e.rotulo else eid


# ---------------------------------------------------------------------------
# Visão estrutural usada pelo resolvedor original (RC2, RC3, RC4)
# ---------------------------------------------------------------------------

def visao_estrutural(pacote: PacoteContexto, shapes: list[dict[str, Any]], lines: list[dict[str, Any]]):
    """Filtra a entrada bruta para o resolvedor estrutural original.

    Retira piscinas colapsadas (RC2) e anotações (RC4), mantém só fluxos de sequência (RC3)
    e devolve o mapa de eventos com os papéis do contexto (inclui eventos de classe não BPMN).
    """
    a = pacote.artefato
    colapsadas = {p.id for p in a.piscinas if p.colapsada}
    anotacoes = {e.id for e in a.elementos.values() if e.papel == "anotacao"}
    seq = {f.id for f in a.fluxos if f.tipo == "sequencia"}
    shapes_f = [s for s in shapes if s.get("id") not in colapsadas | anotacoes]
    lines_f = [ln for ln in lines if str(ln.get("id", "")) in seq]
    mapa = {"evento_inicio": "start", "evento_fim": "end", "evento_intermediario": "intermediate", "evento_isolado": "isolated"}
    eventos = {e.id: mapa[e.papel] for e in a.elementos.values() if e.papel in mapa}
    return shapes_f, lines_f, eventos


# ---------------------------------------------------------------------------
# RC1 — observabilidade
# ---------------------------------------------------------------------------

def _rc1(codigo: str, p: PacoteContexto) -> Resultado | None:
    if codigo not in DEPENDENCIA_QOC:
        return None
    prop, motivo = DEPENDENCIA_QOC[codigo]
    if codigo == "SI10" and not p.artefato.por_papel("gateway"):
        return Resultado("nao_aplicavel", "Diagrama não possui gateways.", "RC1")
    if p.qoc.observavel(prop):
        return None
    return Resultado("nao_avaliado",
                     f"Inobservável nesta entrada (QoC: {prop} ausente no formato {p.artefato.ferramenta}): {motivo}. "
                     "É limite da entrada, não incerteza da percepção; requer verificação humana ou outra modalidade (imagem).",
                     "RC1")


# ---------------------------------------------------------------------------
# RC5 — contexto do exercício
# ---------------------------------------------------------------------------

def _faltantes(itens: list[ItemEsperado], rotulos: list[str]) -> tuple[list[str], list[str]]:
    ok, falta = [], []
    for it in itens:
        (ok if any(casa(r, it) for r in rotulos) else falta).append(it.nome)
    return ok, falta


def _rc5(codigo: str, p: PacoteContexto) -> Resultado | None:
    ex, a = p.exercicio, p.artefato
    if ex is None:
        return None
    tarefas = [e.rotulo for e in a.por_papel("tarefa")]
    eventos = a.por_papel("evento_inicio", "evento_fim", "evento_intermediario", "evento_isolado")
    gateways = [e.rotulo for e in a.por_papel("gateway")]
    atores = [r for pi in a.piscinas for r in pi.raias] + [pi.nome for pi in a.piscinas if pi.nome]
    base = f"Contexto do exercício {ex.id_exercicio} ({ex.processo})"

    def comparar(cod, itens, rotulos, tipo):
        ok, falta = _faltantes(itens, rotulos)
        if not itens:
            return None
        if falta:
            return Resultado("nao_cumprido", f"{base}: {tipo} esperados ausentes: {', '.join(falta)}. "
                             f"Encontrados: {', '.join(ok) or 'nenhum'}.", "RC5", tipo)
        return Resultado("cumprido", f"{base}: {tipo} esperados modelados, {len(itens)} de {len(itens)} "
                         f"({', '.join(ok)}).", "RC5", tipo)

    if codigo == "P1":
        return comparar(codigo, ex.atividades, tarefas, "atividades")
    if codigo == "P2":
        return comparar(codigo, ex.atores, atores, "atores")
    if codigo == "P5":
        return comparar(codigo, ex.decisoes, gateways, "decisões (gateways)")
    if codigo == "P3":
        papeis_esperados = sorted({i.papel for i in ex.eventos if i.papel in ("inicio", "fim")})
        presentes = {"inicio": [e for e in eventos if e.papel == "evento_inicio"],
                     "fim": [e for e in eventos if e.papel == "evento_fim"]}
        falta = [pp for pp in papeis_esperados if not presentes[pp]]
        if falta:
            return Resultado("nao_cumprido", f"{base}: faltam eventos de {', '.join(falta)} esperados pelo enunciado.", "RC5", "eventos")
        return Resultado("cumprido", f"{base}: eventos de {' e '.join(papeis_esperados)} esperados estão modelados "
                         f"({len(eventos)} evento(s) no diagrama).", "RC5", "eventos")
    if codigo == "P4":
        if not ex.objetos:
            return Resultado("nao_aplicavel", f"{base}: o exercício não pede objetos de dados nem artefatos "
                             f"(elementos esperados: {', '.join(ex.tipos_elemento_esperados)}).", "RC5", "objetos")
        return comparar(codigo, ex.objetos, [e.rotulo for e in a.elementos.values()], "objetos")
    if codigo == "BP6":
        piscinas = [pi for pi in a.piscinas if not pi.colapsada]
        if not piscinas:
            return None
        sem_nome = [pi for pi in piscinas if not pi.nome]
        if sem_nome:
            return Resultado("nao_cumprido", f"{base}: a piscina do processo está sem nome (campo de título vazio na entrada); "
                             f"esperado um nome que remeta a '{ex.processo}'.", "RC5", "piscina")
        nome = piscinas[0].nome
        toks = _norm(nome)
        if any(t.startswith(r) for t in toks for r in ex.termos_processo):
            return Resultado("cumprido", f"{base}: o nome da piscina '{nome}' corresponde ao processo.", "RC5", nome)
        return Resultado("nao_cumprido", f"{base}: o nome da piscina '{nome}' não remete ao processo '{ex.processo}'.", "RC5", nome)
    if codigo == "SI11":
        errados, certos = [], []
        papel_de = {"inicio": "evento_inicio", "fim": "evento_fim", "fim_alternativo": "evento_fim",
                    "intermediario": "evento_intermediario"}
        for it in ex.eventos:
            achados = [e for e in a.elementos.values() if e.rotulo and casa(e.rotulo, it)]
            for e in achados:
                if e.papel == papel_de.get(it.papel or "", e.papel):
                    certos.append(f"'{e.rotulo}' ({it.papel})")
                elif not e.papel.startswith("evento"):
                    errados.append(f"'{e.rotulo}' foi modelado como {e.papel}, mas o exercício o descreve como evento ({it.papel})")
                else:
                    errados.append(f"'{e.rotulo}' tem papel {e.papel}, esperado {it.papel}")
        if errados:
            return Resultado("nao_cumprido", f"{base}: " + "; ".join(errados) + ".", "RC5", "eventos")
        if certos:
            return Resultado("cumprido", f"{base}: eventos esperados com o tipo coerente: {', '.join(certos)}.", "RC5", "eventos")
        return None
    if codigo == "SE3":
        tarefas_el = a.por_papel("tarefa")
        if not tarefas_el:
            return Resultado("nao_aplicavel", "Diagrama não possui tarefas.", "RC5")
        resultado = []
        for e in tarefas_el:
            toks = _norm(e.rotulo)
            if toks and not toks[0].endswith(INFINITIVO):
                evento = next((it for it in ex.eventos if casa(e.rotulo, it)), None)
                extra = f" (o exercício descreve '{evento.nome}' como evento)" if evento else ""
                resultado.append(f"'{e.rotulo}' não começa por verbo de ação{extra}")
        if resultado:
            return Resultado("nao_cumprido", f"{base}: tarefa(s) que representam resultado ou estado, não ação: "
                             + "; ".join(resultado) + ".", "RC5", "tarefas")
        return Resultado("cumprido", f"{base}: todas as {len(tarefas_el)} tarefas começam por verbo de ação.", "RC5", "tarefas")
    return None


# ---------------------------------------------------------------------------
# RC6 — caminhos no grafo de sequência
# ---------------------------------------------------------------------------

def _nos_de_fluxo(a: ContextoArtefato) -> list[str]:
    return [e.id for e in a.elementos.values() if e.papel not in ("anotacao", "outro")]


def _rc6(codigo: str, p: PacoteContexto) -> Resultado | None:
    a = p.artefato
    nos = _nos_de_fluxo(a)
    if not nos:
        return None
    inicios = [e.id for e in a.por_papel("evento_inicio")]
    fins = {e.id for e in a.por_papel("evento_fim")}
    gateways = [e for e in a.por_papel("gateway") if e.saida >= 2]

    if codigo == "SI6":
        res = []
        for pi in [x for x in a.piscinas if not x.colapsada]:
            entradas = [n for n in nos if a.elementos[n].piscina == pi.id and a.elementos[n].entrada == 0
                        and a.elementos[n].saida > 0]
            if len(entradas) != 1:
                res.append(f"piscina {repr(pi.nome) if pi.nome else '(sem nome)'} tem {len(entradas)} ponto(s) de início do fluxo: "
                           + ", ".join(f"{_nome(a, n)} ({a.elementos[n].papel})" for n in entradas))
        if res:
            return Resultado("nao_cumprido", "Contexto de caminhos: " + "; ".join(res)
                             + ". Elementos sem entrada funcionam como início adicional do fluxo.", "RC6")
        if not [x for x in a.piscinas if not x.colapsada]:
            return None
        return Resultado("cumprido", "Contexto de caminhos: cada piscina tem um único ponto de início do fluxo ("
                         + ", ".join(_nome(a, n) for n in inicios) + ").", "RC6")

    if codigo == "L4":
        if not inicios or not fins:
            return None
        alcancados = a.alcancaveis(inicios)
        orfaos = [n for n in nos if n not in alcancados]
        sem_saida = [n for n in nos if a.elementos[n].saida == 0 and n not in fins and n not in orfaos]
        if orfaos or sem_saida:
            det = [f"{_nome(a, n)} (não é alcançado a partir do início)" for n in orfaos]
            det += [f"{_nome(a, n)} (interrompe o fluxo: sem saída e não é evento de fim)" for n in sem_saida]
            return Resultado("nao_cumprido", "Contexto de caminhos: elemento(s) desconectados do fluxo principal: "
                             + "; ".join(det) + ".", "RC6")
        return Resultado("cumprido", f"Contexto de caminhos: todos os {len(nos)} elementos estão entre o início e um fim do fluxo.", "RC6")

    if codigo in ("SI7", "BP3"):
        if not a.por_papel("gateway"):
            return Resultado("nao_aplicavel", "Diagrama não possui gateways.", "RC6")
        if not gateways:
            return Resultado("nao_aplicavel", "Nenhum gateway de decisão com dois ou mais fluxos de saída.", "RC6")

    if codigo == "SI7":
        interrompidos, ok = [], []
        for g in gateways:
            ancestrais = a.alcancaveis([g.id], reverso=True)
            for f in [f for f in a.fluxos if f.tipo == "sequencia" and f.origem == g.id]:
                ramo = a.alcancaveis([f.destino], bloqueio=ancestrais)
                terminais = [n for n in ramo if a.elementos.get(n) and a.elementos[n].saida == 0]
                nome_ramo = f"'{f.rotulo}'" if f.rotulo else "sem rótulo"
                ruins = [n for n in terminais if n not in fins]
                if ruins:
                    interrompidos.append(f"ramo {nome_ramo} de {_nome(a, g.id)} termina em "
                                         + ", ".join(f"{_nome(a, n)} ({a.elementos[n].papel})" for n in ruins)
                                         + ", sem evento de término")
                else:
                    ok.append(f"ramo {nome_ramo} de {_nome(a, g.id)}")
        if interrompidos:
            return Resultado("nao_cumprido", "Contexto de caminhos: " + "; ".join(interrompidos) + ".", "RC6")
        return Resultado("cumprido", "Contexto de caminhos: todos os ramos de decisão terminam em evento de fim ou retornam ao fluxo ("
                         + "; ".join(ok) + ").", "RC6")

    if codigo == "BP3":
        exigem, sem_conv = [], []
        for g in gateways:
            ancestrais = a.alcancaveis([g.id], reverso=True)
            ramos = [a.alcancaveis([f.destino], bloqueio=ancestrais)
                     for f in a.fluxos if f.tipo == "sequencia" and f.origem == g.id]
            comuns = set.intersection(*ramos) if len(ramos) > 1 else set()
            if not comuns:
                continue
            exigem.append(_nome(a, g.id))
            # o primeiro nó comum deve ser um gateway de convergência
            primeiros = [n for n in comuns if not (set(a.antecessores(n)) & comuns)]
            if not any(a.elementos.get(n) and a.elementos[n].papel == "gateway" and a.elementos[n].entrada >= 2 for n in primeiros):
                sem_conv.append(f"{_nome(a, g.id)} (ramos se reencontram em {', '.join(_nome(a, n) for n in primeiros)})")
        if sem_conv:
            return Resultado("nao_cumprido", "Contexto de caminhos: ramos que se reencontram sem gateway de convergência: "
                             + "; ".join(sem_conv) + ".", "RC6")
        if not exigem:
            return Resultado("cumprido", "Contexto de caminhos: os ramos de cada decisão terminam ou retornam ao fluxo sem se reencontrar; "
                             "convergência não é exigida.", "RC6")
        return Resultado("cumprido", "Contexto de caminhos: ramos que se reencontram passam por gateway de convergência ("
                         + ", ".join(exigem) + ").", "RC6")

    if codigo == "SI2":
        if len(a.piscinas) < 2:
            return Resultado("nao_aplicavel", "Diagrama possui apenas uma piscina; não há fluxo de mensagem a verificar.", "RC3")
        if not p.qoc.tem_tipo_de_fluxo:
            return None
        msg = [f for f in a.fluxos if f.tipo == "mensagem"]
        return Resultado("cumprido", f"Contexto do artefato: {len(msg)} fluxo(s) de mensagem, todos entre piscinas distintas.", "RC3")
    return None


# ---------------------------------------------------------------------------
# Entrada única
# ---------------------------------------------------------------------------

def avaliar(codigo: str, pacote: PacoteContexto) -> Resultado | None:
    """Aplica as regras de contexto ao critério. None: o critério segue o caminho original."""
    for regra in (_rc1, _rc5, _rc6):
        r = regra(codigo, pacote)
        if r is not None:
            return r
    return None
