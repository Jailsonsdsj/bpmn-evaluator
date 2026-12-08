"""Modelo de contexto da avaliação de um diagrama BPMN (modelagem).

Entidades (orientadas a objetos):
  ContextoExercicio  — o que o exercício pede (informado: metadados do exercício)
  ContextoArtefato   — o que o diagrama contém, elevado do JSON bruto (percebido, determinístico)
  QoC                — o que o formato de entrada permite observar (derivado)
  PacoteContexto     — agregado entregue ao raciocínio e às etapas seguintes (disseminação)

Nenhuma entidade decide nota. O contexto só informa o status de critérios e a justificativa.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass
class ItemEsperado:
    """Elemento que o exercício espera, descrito por alternativas de radicais.

    `termos` é uma lista de alternativas; cada alternativa é uma lista de radicais que
    precisam aparecer (como prefixo de alguma palavra) no rótulo. Ex.: [["triag"], ["curricul"]].
    """
    nome: str
    termos: list[list[str]]
    papel: str | None = None  # eventos: inicio | fim | fim_alternativo | intermediario


@dataclass
class ContextoExercicio:
    id_exercicio: str
    processo: str
    termos_processo: list[str]
    tipos_elemento_esperados: list[str]
    atividades: list[ItemEsperado] = field(default_factory=list)
    atores: list[ItemEsperado] = field(default_factory=list)
    eventos: list[ItemEsperado] = field(default_factory=list)
    decisoes: list[ItemEsperado] = field(default_factory=list)
    objetos: list[ItemEsperado] = field(default_factory=list)
    fonte: str = ""


@dataclass
class Piscina:
    id: str
    nome: str
    raias: list[str]
    elementos: list[str]
    linhas: list[str]
    colapsada: bool  # sem elementos internos: caixa-preta (participante externo)


@dataclass
class Elemento:
    id: str
    classe: str
    rotulo: str
    papel: str  # tarefa | gateway | evento_inicio | evento_fim | evento_intermediario | evento_isolado | anotacao | outro
    piscina: str | None
    entrada: int  # grau de entrada em fluxos de sequência
    saida: int    # grau de saída em fluxos de sequência
    papel_inferido: bool = False  # True quando o papel vem de classe não BPMN (QoC baixa)


@dataclass
class Fluxo:
    id: str
    origem: str
    destino: str
    rotulo: str
    tipo: str  # sequencia | mensagem


@dataclass
class ContextoArtefato:
    ferramenta: str
    piscinas: list[Piscina]
    elementos: dict[str, Elemento]
    fluxos: list[Fluxo]
    anomalias: list[str]

    # ---- consultas usadas pelo raciocínio -------------------------------------------
    def por_papel(self, *papeis: str) -> list[Elemento]:
        return [e for e in self.elementos.values() if e.papel in papeis]

    def sucessores(self, eid: str) -> list[str]:
        return [f.destino for f in self.fluxos if f.tipo == "sequencia" and f.origem == eid]

    def antecessores(self, eid: str) -> list[str]:
        return [f.origem for f in self.fluxos if f.tipo == "sequencia" and f.destino == eid]

    def alcancaveis(self, inicio: list[str], reverso: bool = False, bloqueio: set[str] | None = None) -> set[str]:
        passo = self.antecessores if reverso else self.sucessores
        vistos: set[str] = set()
        pilha = [i for i in inicio if not bloqueio or i not in bloqueio]
        while pilha:
            n = pilha.pop()
            if n in vistos:
                continue
            vistos.add(n)
            pilha.extend(x for x in passo(n) if x not in vistos and (not bloqueio or x not in bloqueio))
        return vistos


@dataclass
class QoC:
    """Qualidade de contexto da entrada: o que o formato permite observar."""
    tem_posicao: bool
    tem_raia_por_elemento: bool
    tem_subtipo_tarefa: bool
    tem_subtipo_gateway: bool
    tem_tipo_de_fluxo: bool
    alertas: list[str] = field(default_factory=list)

    def observavel(self, propriedade: str) -> bool:
        return bool(getattr(self, f"tem_{propriedade}", True))


@dataclass
class PacoteContexto:
    exercicio: ContextoExercicio | None
    artefato: ContextoArtefato
    qoc: QoC

    def resumo(self) -> dict[str, Any]:
        """Versão compacta e serializável, enviada às etapas seguintes (Agentes 2 e 3)."""
        a = self.artefato
        return {
            "exercicio": None if self.exercicio is None else {
                "id": self.exercicio.id_exercicio,
                "processo": self.exercicio.processo,
                "tipos_elemento_esperados": self.exercicio.tipos_elemento_esperados,
                "atividades": [i.nome for i in self.exercicio.atividades],
                "atores": [i.nome for i in self.exercicio.atores],
                "eventos": [f"{i.nome} ({i.papel})" for i in self.exercicio.eventos],
                "decisoes": [i.nome for i in self.exercicio.decisoes],
                "objetos": [i.nome for i in self.exercicio.objetos],
            },
            "artefato": {
                "ferramenta": a.ferramenta,
                "piscinas": [{"nome": p.nome, "raias": p.raias, "colapsada": p.colapsada} for p in a.piscinas],
                "tarefas": len(a.por_papel("tarefa")),
                "gateways": len(a.por_papel("gateway")),
                "eventos": len(a.por_papel("evento_inicio", "evento_fim", "evento_intermediario", "evento_isolado")),
                "fluxos_sequencia": sum(f.tipo == "sequencia" for f in a.fluxos),
                "fluxos_mensagem": sum(f.tipo == "mensagem" for f in a.fluxos),
                "anomalias": a.anomalias,
            },
            "qoc": asdict(self.qoc),
        }
