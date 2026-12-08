# Contexto do projeto — estado atual

> **Documento vivo.** Leia antes de qualquer tarefa neste repositório. Ao terminar uma tarefa que mude o estado descrito aqui (arquitetura, decisões, o que funciona, riscos, perguntas respondidas), **atualize este arquivo e o [BACKLOG.md](BACKLOG.md) no mesmo commit**. Regras de manutenção no fim do arquivo.
>
> Última atualização: 2026-12-08 — módulo de modelo de contexto (`agents/context/`, branch `feat/modelo-contexto`).

---

## 1. O que é este projeto

Sistema de apoio à correção de diagramas BPMN da disciplina de Gestão de Processos de Negócio (GPN, CIn-UFPE). Recebe o diagrama do estudante, o checklist pontuado da disciplina e o enunciado do exercício; devolve nota, feedback formativo por erro e os itens que o avaliador humano precisa revisar.

É o artefato da pesquisa de mestrado *"Metodologia de interação humano-IA para avaliação e feedback formativo de modelos BPMN no ensino de gestão de processos de negócio"* (Jailson Soares da Silva Júnior, UFPE, defesa prevista para ago. 2027).

### Duas fases, dois documentos de referência

| Fase | Situação | Referência |
|---|---|---|
| **MVP** — trabalho da disciplina TALP1, 3 desenvolvedores, 3 agentes | Concluído e aprovado (jun. 2026) | Artigo *"Avaliação Exploratória de um Protótipo Híbrido Humano-IA…"* |
| **Versão final** — artefato do mestrado, multiusuário, com interface e deploy | **Em início** (nov. 2026) | Projeto de mestrado *"Metodologia de Interação Humano-IA…"* |

A divisão em **três agentes do MVP foi consequência da avaliação da disciplina** (um agente por desenvolvedor), não uma decisão de arquitetura. Ela não precisa ser preservada.

Os PDFs dos dois documentos não estão no repositório (ver pergunta P12).

---

## 2. Aonde a versão final precisa chegar

O projeto de mestrado define o artefato como uma arquitetura de **cinco etapas**:

1. **Percepção** — LLMs analisam o diagrama, **em imagem e em XML BPMN**, e apontam erros por critério do checklist.
2. **Confiança** — cada diagrama é processado em **múltiplas execuções**; a concordância entre elas estima a confiança de cada apontamento (Lyu et al., 2025).
3. **Pontuação** — motor determinístico converte erros confirmados em nota, com os pesos do **checklist hierarquizado**.
4. **Revisão humana** — apontamentos abaixo do limiar vão ao avaliador, que confirma, corrige ou descarta. A interface **registra tempo, intervenções e casos sinalizados**.
5. **Feedback** — a partir dos erros confirmados: problema, critério violado, próximo passo.

Princípios que não mudam: o LLM nunca decide pontuação; a decisão de nota é humana; o sistema sinaliza incerteza em vez de afirmar erro com convicção.

### O que a pesquisa exige do software

- **Instrumentação é requisito, não extra.** As variáveis dependentes do quasi-experimento (tempo por diagrama, número de intervenções, taxa de casos sinalizados) saem dos registros da interface de revisão.
- **Reprodutibilidade**: cada avaliação precisa guardar versão do checklist, modelo, prompts, número de execuções e limiar usados.
- **Limiar e número de execuções configuráveis** — serão calibrados na Fase 3 em amostra disjunta da linha de base.
- **Anonimização**: diagramas tratados sem identificação dos estudantes.
- Possível condição de comparação **LLM-as-a-judge** (pontuação direta pelo LLM) na Fase 5 — ainda em análise.

### Cronograma da pesquisa

| Período | Fase | Entregável |
|---|---|---|
| nov. 2026 – jan. 2027 | Fase 0 — organização do corpus e metadados | Corpus organizado |
| dez. 2026 – fev. 2027 | Fase 1 — hierarquização do checklist | Checklist priorizado e ponderado |
| dez. 2026 – mar. 2027 | Fase 3 — calibração dos LLMs, XML BPMN, piloto multimodal | Pipeline endurecido; limiar de confiança |
| fev. – mar. 2027 | Fase 2 — linha de base manual | Tempo e NASA-TLX da linha de base |
| fev. – mar. 2027 | Fase 4 — motor de pontuação, feedback, interface de revisão | Protótipo instrumentado |
| 2027.1 | Fase 5 — aplicação na turma, painel, rubrica | Concordância (α, κ, ICC); impacto |
| mai. – ago. 2027 | Redação e defesa | Dissertação |

**Data dura para o software:** o sistema instrumentado precisa estar no ar antes do início de 2027.1.

---

## 3. Como o código funciona hoje

Verificado por leitura do código e execução em 2026-11-16 (branch `develop`, 71 testes passando).

```
main.py  (subprocessos em sequência; estado em arquivos JSON em evaluation/results/)
  ├─ agents.agent1_analyst    → BPMNEvidence.json
  ├─ agents.agent2_evaluator  → BPMNAssessment.json
  ├─ input("Pressione ENTER") ← revisão humana: editar o JSON à mão
  └─ agents.agent3_feedback   → BPMNFeedback.json + .md
```

### Agente 1 — Mapeador (`agents/agent1_analyst/`)

- **Não faz nenhuma chamada a LLM.** É 100% determinístico.
- Os 16 critérios `estrutural` (mais SI7 e BP2) são resolvidos por regras em `preprocessing.py`, sobre mapa de conectividade, mapa de raias e classificação de eventos.
- Os demais passam por heurísticas de palavra-chave em `agent.py`; a maioria termina em `nao_avaliado`.
- **Só funciona com o JSON bruto do LucidChart.** As regras estruturais leem `pages[].items.shapes/lines`.
- O único uso de LLM no caminho do Agente 1 é o leitor de imagem/PDF (`diagram/reader.py`, SDK `anthropic` direto), que converte para o esquema simplificado — e esse esquema não alimenta as regras estruturais (ver R3).

### Módulo de modelo de contexto (`agents/context/`, opcional)

- Ligado por `--contexto on` em `main.py` e no Agente 1 (padrão `off`: comportamento idêntico ao anterior, verificado por teste).
- **Aquisição:** eleva o JSON Lucidchart a `ContextoArtefato` (papel BPMN de cada elemento, fluxo de sequência × mensagem por `contains.lines`, piscinas colapsadas, `UMLEndBlock` como evento provável, texto solto como anotação) e calcula a `QoC` da entrada (posição, raia por elemento, subtipo de tarefa e gateway). Lê os metadados do exercício (`evaluation/dataset/contexto/P1.json`).
- **Raciocínio:** regras determinísticas RC1–RC6 decidem o status de critérios antes do caminho original: RC1 observabilidade (L1–L3, L5, BP9, SI9, SI10, SI15, SE4 → `nao_avaliado` com motivo de QoC); RC5 contexto do exercício (P1–P5, BP6, SI11, SE3); RC6 caminhos no grafo de sequência (SI6, SI7, BP3, L4); RC2–RC4 entram pela visão estrutural entregue ao resolvedor original.
- **Disseminação:** `BPMNContext.json` ao lado das evidências; o Agente 2 recebe o resumo no prompt (`--context`). Não muda status, penalidade nem limiar. Observações decididas pelo contexto começam com `[Modelo de contexto · RCn]`.
- Só há metadados do exercício P1. As regras RC5 dependem de metadados por exercício (Fase 0).
- Avaliação sem × com o módulo em `evaluation/contexto/` (gabarito, execuções, `comparar.py`, `resultados.md`). Lote incompleto (B19).
- `claude-sonnet-4-5` foi aposentado em 2026-11-30 e modelos novos recusam `temperature`: `LLM_OMIT_TEMPERATURE=1` deixa de enviá-lo (B18). `LLM_MAX_TOKENS` define o limite de saída quando o agente não o fixa; com o padrão de 4096, a resposta do Agente 2 era truncada nos últimos critérios.

### Agente 2 — Validador (`agents/agent2_evaluator/`)

- Recebe só o texto das evidências; **não vê o diagrama**.
- Uma chamada de planejamento + uma chamada que devolve `justification` e `confidence` por critério. A confiança é **autorrelatada pelo modelo**.
- Laço de reflexão: reavalia itens com confiança abaixo do limiar; **não pode mudar o status**. Para na primeira iteração se a confiança *média* já estiver acima do limiar.
- Copia a penalidade de `BPMNEvidence.value` e define `applied_penalty` pelo status — em Python, sem LLM.

### Revisão humana (`main.py`)

- `input()` no terminal enquanto o avaliador edita `BPMNAssessment.json`.
- **Não há cálculo de diff nem arquivo `human_interventions_*.json`**, apesar de documentado no CLAUDE.md.

### Agente 3 — Feedback (`agents/agent3_feedback/`)

- `grading.py`: nota determinística. Cada categoria parte de `peso × 10` e perde as penalidades dos itens `nao_cumprido`, com piso zero.
- Uma chamada de LLM por erro (onde / por quê / como corrigir), recebendo enunciado e diagrama normalizado; depois uma chamada que redige o relatório em Markdown.
- Monitoramento de cobertura em Python: nova tentativa para feedback vazio, fallback determinístico, tabela de notas reposta se o LLM a alterar.
- **Não usa a frase de feedback pré-escrita do checklist**, apesar de documentado.

### Infraestrutura

- `agents/shared_tools/llm.py`: fábrica de modelo independente de provedor (LangChain `init_chat_model`), configurada por `LLM_PROVIDER` / `MODEL_NAME` / `LLM_BASE_URL`.
- Docker para execução local por CLI. Sem API, sem banco de dados, sem autenticação, sem interface web (há um seletor de arquivos em Tkinter no Agente 1).

### Checklist (`evaluation/dataset/Checklist.csv`)

38 critérios: sintaxe 14 (3,0 pts), proposta 5 (2,0), semântica 4 (2,0), boas práticas 10 (2,0), legibilidade 5 (1,0). Total 10,0. Tipos: 16 estruturais, 5 semiestruturais, 17 interpretativos. Colunas além das documentadas: `Código`, `tipo_avaliacao`, `justificativa_classificacao`. Não existe SI14 (a numeração pula de SI13 para SI15).

### Resultados medidos no MVP (do artigo)

| Indicador | Diagrama OK | Diagrama NOTOK |
|---|---|---|
| Consistência de status entre 3 execuções | 38/38 | 38/38 |
| Acurácia contra o gabarito | 24/38 (63%) | 20/38 (53%) |
| Acurácia nos critérios estruturais | 88% | 80% |
| Erros inexistentes apontados | 1 (BP3) | — |
| Erros reais detectados | — | 3 de 9 |
| Erros reais apenas sinalizados para revisão | — | 3 de 9 |

Nota calculada nos resultados salvos: 9,8 (OK) e 8,1 (NOTOK, que tem 9 erros reais).

---

## 4. O que está coerente com a proposta final

**Pronto ou reaproveitável quase sem mudança**

| Item | Onde | Observação |
|---|---|---|
| Pontuação determinística a partir do checklist | `agent3_feedback/grading.py`, regra de `applied_penalty` no Agente 2 | É o núcleo da contribuição (iii). Falta extrair para um módulo próprio e resolver R7. |
| Quatro status, com `nao_aplicavel` ≠ `nao_avaliado` | `contracts.py` | Sustenta o achado "falha segura" do artigo. |
| Regras estruturais sobre o grafo | `agent1_analyst/preprocessing.py` | Melhor desempenho do MVP. A lógica é reaproveitável; a leitura da entrada não (R3). |
| Geração de feedback com cobertura garantida | `agent3_feedback/` | Estrutura onde/por quê/como já atende Hattie & Timperley. |
| Fábrica de LLM independente de provedor | `shared_tools/llm.py` | Coerente com "o artefato é a arquitetura, não um LLM específico" e com a calibração de vários modelos. |
| Checklist com tipo de avaliação por critério | `Checklist.csv` | Base para rotear critério → regra ou LLM. |
| Suíte de testes | `agents/*/test_*.py` | 71 testes, sem depender de rede. |

**Coerente no desenho, incompleto na implementação**

- Revisão humana entre validação e feedback — existe como pausa no terminal, sem registro.
- Confiança por item com limiar configurável — existe, mas a medida não é a que a proposta descreve (R2).
- Contratos entre etapas — existem, mas perdem informação necessária (R6).

---

## 5. Riscos e o que não faz sentido

Ordenados por impacto na pesquisa.

**R1 — A etapa de percepção por LLM não existe.**
O Agente 1 não chama LLM. Os 17 critérios interpretativos e 5 semiestruturais são decididos por palavra-chave ou ficam `nao_avaliado`. A proposta final tem a percepção por LLM como etapa (i), e a Fase 3 é a sua calibração. É o maior trabalho pendente. O artigo afirma que os critérios interpretativos "permanecem sob avaliação do modelo", o que não corresponde ao código em `develop` (ver P1).

**R2 — A confiança não é a descrita na proposta.**
A proposta usa concordância entre múltiplas execuções. O MVP usa a confiança que o próprio modelo declara, sobre um texto, sem ver o diagrama. O artigo já mediu variação de até 0,35 entre execuções — maior que a distância típica até o limiar. Além disso, com o Agente 1 determinístico, repetir execuções não produziria variação nenhuma: a medida da proposta só passa a existir depois de R1.

**R3 — Acoplamento ao LucidChart.**
As regras estruturais só leem o export bruto do LucidChart. Testado em 2026-11-16: o diagrama de exemplo no esquema simplificado documentado no CLAUDE.md produz 22 `nao_aplicavel` e 4 `nao_cumprido` falsos (P1, P2, P3, P5 — 1,6 ponto de penalidade indevida). Diagramas vindos do leitor de imagem/PDF caem no mesmo caminho. A proposta pede XML BPMN + imagem.

**R4 — Critérios de proposta dão `cumprido` sem comparar com o enunciado.** (Mitigado com `--contexto on` para exercícios que têm metadados; sem o módulo, continua valendo.)
P1, P2, P3 e P5 são marcados `cumprido` se existir *qualquer* tarefa, ator, evento ou gateway. P5 é um dos itens mais pesados (0,6). É um falso negativo estrutural: um diagrama sem os gateways esperados passa. Fere o princípio de não afirmar com convicção o que não foi verificado.

**R5 — Erro que não é percebido nunca chega ao humano.**
A revisão é acionada por confiança baixa. No NOTOK, 3 de 9 erros reais passaram com confiança alta (SI6 com 0,95). A proposta declara isso como limitação, mas a interface pode mitigar: mostrar o diagrama ao lado dos apontamentos e permitir ao avaliador **adicionar** um erro, não só confirmar ou descartar.

**R6 — Contratos perdem informação.**
(a) `criterion_id` sai como `syntax_1`, não `SI1`; o código do checklist se perde, e a ligação com gabarito e artigo passa a depender da ordem das linhas do CSV. (b) `element` é texto livre, frequentemente `"diagrama"`; sem IDs de elementos não dá para destacar o erro na interface. (c) Não há campo para a origem do apontamento (regra ou LLM) nem para os votos por execução.

**R7 — Semântica dos pesos é ambígua, e o checklist vai mudar.**
Hoje o peso da categoria funciona como teto de perda (`peso × 10`) e as penalidades são absolutas; coincide porque as penalidades de cada categoria somam exatamente o teto. Com o checklist hierarquizado da Fase 1 isso deixa de valer. O motor de pontuação precisa de uma regra explícita e de checklist versionado.

**R8 — Regras estruturais com falha conhecida.**
BP3 (convergência de gateways) gera falso erro nos dois diagramas. L4 marcou `cumprido` com tarefas desconectadas. SI6 só conta eventos de início. Determinístico não é sinônimo de correto, e essas regras não recebem sinal de incerteza.

**R9 — Registro de intervenções humanas não existe.**
É o "dado primário de pesquisa" e a fonte das variáveis de carga docente. Hoje nada é gravado.

**R10 — Laço de reflexão e planejamento do Agente 2 agregam pouco.**
O laço não pode mudar o status e quase nunca roda (a parada usa a confiança média). O plano é gerado e guardado, mas não muda nenhuma decisão. Custam chamadas de LLM sem efeito mensurado. Faziam sentido como demonstração de padrões agênticos para a disciplina.

**R11 — Arquitetura de execução não suporta múltiplos usuários.**
Subprocessos em sequência, arquivos com nome fixo em uma pasta compartilhada (duas execuções simultâneas se sobrescrevem), pausa por `input()`, um `.env` global.

**R12 — Base de validação muito pequena.**
Um processo, dois diagramas, gabarito de um avaliador. Não há gabarito em formato legível por máquina no repositório, nem script que calcule acurácia. Os dez conjuntos em `evaluation/results/Tests/` têm notas idênticas (9,8 e 8,1) e parecem repetições do mesmo par de diagramas (ver P10).

**R13 — Dados de estudantes em provedores externos.**
O deploy enviará diagramas de alunos a APIs de terceiros. Precisa de anonimização na entrada e, possivelmente, de aprovação ética (ver P8).

**R14 — Documentação e código divergem.**
CLAUDE.md descreve diff de revisão, uso da frase de feedback do checklist, esquema simplificado de entrada, cronograma de entregas da disciplina e SI14/SI16 — nada disso corresponde ao código. `main.py` aponta para arquivos padrão que não existem. Os módulos `checklist/` e `diagram/` estão duplicados e já divergentes entre `agent1_analyst/` e `shared_tools/`. `.DS_Store` está versionado.

---

## 6. A arquitetura de três agentes ainda faz sentido?

**Não como está.** A sequência de etapas continua válida; a divisão em três "agentes" não corresponde às cinco etapas da proposta.

| Etapa da proposta | No MVP | Na versão final (recomendado) |
|---|---|---|
| Percepção | Agente 1 (sem LLM) | **Ingestão** (XML BPMN / LucidChart / imagem → modelo interno único) + **regras** determinísticas + **percepção por LLM** para critérios interpretativos e visuais |
| Confiança | Agente 2 (autorrelato) | **Estimador de confiança** por concordância entre N execuções da percepção — código, não agente |
| Pontuação | Dividida entre Agente 2 e Agente 3 | **Motor de pontuação** próprio, puro, sem LLM, com checklist versionado |
| Revisão humana | `input()` | **Interface web** instrumentada |
| Feedback | Agente 3 | **Gerador de feedback** (aproveita o Agente 3) |

Consequências:

- **O Agente 2 deixa de existir como agente.** Suas duas funções úteis (confiança e associação de penalidade) viram o estimador e o motor de pontuação. Reflexão e planejamento saem.
- **Só duas etapas usam LLM**: percepção e feedback. O restante é código comum, testável e auditável — o que reforça o argumento central da dissertação.
- **"Agente" deixa de ser o termo certo.** Nenhum componente decide o próprio fluxo; são etapas de um pipeline. A dissertação fala em "arquitetura de interação", e nomear por etapa a descreve melhor.
- **Ponto de atenção:** o texto do projeto (Fase 3) fala em "endurecimento do protótipo de pipeline com três agentes". A mudança é compatível — a proposta deixa "as decisões arquiteturais do sistema" em aberto —, mas convém alinhar com a orientação (P2).

Esta é uma recomendação; **a decisão ainda não foi tomada**.

---

## 7. Perguntas em aberto

Mover para a seção 8 quando respondidas.

**Arquitetura**
- **P1.** O artigo diz que critérios interpretativos são avaliados pelo LLM e que o status foi "estabilizado pela configuração do modelo". Em `develop` o Agente 1 não chama LLM. Existiu uma versão com LLM que foi removida, ou o texto descreve a intenção?
- **P2.** A reorganização em cinco etapas (seção 6) está aprovada? Precisa passar pela orientação?
- **P3.** Formato de entrada da versão final: XML BPMN 2.0 de qual ferramenta (bpmn.io, Camunda, Bizagi)? Os alunos de 2027.1 vão continuar no LucidChart? O LucidChart não exporta BPMN XML padrão — isso define se a imagem é complemento ou entrada principal.
- **P4.** O corpus retrospectivo (223 avaliações) está em que formato — LucidChart JSON, imagem, PDF? Isso define o que a ingestão precisa ler para as Fases 0–3.

**Produto e uso**
- **P5.** Quem são os usuários? Só o pesquisador em 2027.1, ou também professor e monitores? Estudantes acessam o sistema ou recebem o feedback por outro canal?
- **P6.** "Múltiplos usuários" significa quantos, e com que papéis (avaliador, administrador, painel de especialistas)?
- **P7.** O painel de especialistas vai usar o sistema para construir o padrão de referência e aplicar a rubrica às cegas, ou isso fica fora do software?

**Restrições**
- **P8.** Há exigência de comitê de ética ou LGPD para enviar diagramas de alunos a APIs externas? Há preferência por modelo local?
- **P9.** Onde será o deploy (infraestrutura do CIn, nuvem)? Qual o orçamento de LLM? N execuções por diagrama × ~240 diagramas por ciclo multiplica o custo.

**Dados e equipe**
- **P10.** O que são `Ex1`–`Ex5` em `evaluation/results/Tests/`? Cinco exercícios ou cinco execuções do mesmo par? Onde está o gabarito usado no artigo?
- **P11.** O checklist hierarquizado (Fase 1) muda só os pesos ou também o conjunto de critérios? O sistema deve suportar várias versões de checklist ao mesmo tempo?
- **P12.** Os PDFs do artigo e do projeto de mestrado podem ser versionados em `paper/`?
- **P13.** Antonio e Diego continuam no projeto? Os contratos ainda exigem "alinhamento do time"?
- **P14.** Há preferência de stack para a interface e a API?
- **P15.** `origin/main` recebeu commit em 2026-11-16 e `develop` tem renomeações de dataset em stage. Qual branch é a base da versão final?

---

## 8. Decisões tomadas

| Data | Decisão | Motivo |
|---|---|---|
| 2026-06 | MVP aprovado; segue para versão final | Avaliação da disciplina |
| — | O LLM nunca atribui pontuação | Princípio da pesquisa; nota auditável e reprodutível |
| — | A decisão final de nota é humana | Molenaar (2022): aumentar, não substituir |

---

## 9. Como rodar

```bash
.venv/bin/python -m pytest agents -q        # 71 testes, sem rede

.venv/bin/python main.py \
  --diagram  evaluation/dataset/P1-OK_1.json \
  --checklist evaluation/dataset/Checklist.csv \
  --enunciado "evaluation/dataset/P1-Instruções.txt" \
  --output   evaluation/results/
```

Os valores padrão de `main.py` apontam para arquivos que não existem; passe sempre os quatro argumentos. O Agente 1 roda sem chave de API; os Agentes 2 e 3 exigem `.env` configurado.

---

## 10. Regras de manutenção deste documento

1. **Atualize no mesmo commit** da mudança que altera o estado. Ajuste a data no topo.
2. **Descreva o que é, não o que foi feito.** Histórico fica no git; aqui fica o estado atual. Reescreva o trecho em vez de acrescentar notas datadas.
3. **Só afirme o que foi verificado** no código ou em execução. Se for intenção, diga que é intenção.
4. Pergunta respondida sai da seção 7 e vira linha na seção 8. Risco resolvido sai da seção 5.
5. Tarefas vivem no [BACKLOG.md](BACKLOG.md), não aqui.
6. Se este documento e o CLAUDE.md divergirem sobre a versão final, este prevalece — e o CLAUDE.md deve ser corrigido.
