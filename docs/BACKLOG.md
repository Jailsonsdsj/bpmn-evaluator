# Backlog — MVP → versão final

> **Documento vivo.** Contexto e justificativas em [CONTEXT.md](CONTEXT.md) (os códigos R*n* e P*n* apontam para as seções 5 e 7 de lá). Ao concluir, iniciar ou descobrir uma tarefa, **atualize este arquivo no mesmo commit**.
>
> Última atualização: 2026-12-08 — épico EC (módulo de modelo de contexto) e B18 adicionados.

**Estados:** `[ ]` a fazer · `[~]` em andamento · `[x]` concluído · `[?]` bloqueado por pergunta em aberto

**Prioridade:** P0 = bloqueia a pesquisa · P1 = necessário para 2027.1 · P2 = desejável

A ordem dos épicos é a ordem sugerida de execução. Os épicos E1–E3 não dependem de respostas pendentes e podem começar já.

---

## E0 — Decisões que destravam o resto

- [ ] **B01 (P0)** Responder P1–P4 (arquitetura e formato de entrada). Bloqueia E4 e E5.
- [ ] **B02 (P0)** Responder P5–P9 (usuários, ética, deploy, orçamento). Bloqueia E7 e E8.
- [ ] **B03 (P1)** Validar com a orientação a reorganização em cinco etapas (P2).
- [ ] **B04 (P1)** Definir a branch base da versão final e resolver o estado pendente de `develop` (P15).

## E1 — Saneamento do repositório

Sem mudança de comportamento. Prepara o terreno.

- [ ] **B10 (P1)** Unificar `checklist/` e `diagram/` (hoje duplicados e divergentes em `agent1_analyst/` e `shared_tools/`). R14
- [ ] **B12 (P1)** Reescrever o CLAUDE.md para o estado real: remover cronograma da disciplina, esquema simplificado, SI14/SI16, afirmações sobre diff e frase de feedback. R14
- [ ] **B13 (P2)** Remover `.DS_Store` versionado; apagar `mocks/` vazio e `.gitkeep` sobrando; remover a interface Tkinter.
- [ ] **B14 (P2)** Fixar versões em `requirements.txt`; adicionar CI que rode os testes.
- [?] **B15 (P2)** Versionar os PDFs do artigo e do projeto em `paper/`. P12
- [ ] **B16 (P1)** `evaluation/dataset/README.md` ainda cita `OK_1.json`, `NOTOK_1.json`, `OK_1 - v2.json` e `Instruções.txt` (renomeados/removidos). A pasta é protegida: o responsável pelo dataset atualiza.
- [ ] **B17 (P1)** Agente 3 carrega o diagrama LucidChart com `elements=0 flows=0` (log `agent3.diagram_loaded`): o feedback é gerado sem o contexto do diagrama. Resolver junto com B40/B42.

## E2 — Bancada de avaliação

Sem isso, nenhuma mudança na percepção pode ser medida. Fazer antes de E4.

- [?] **B20 (P0)** Colocar o gabarito do artigo no repositório em formato legível por máquina (critério → status esperado, por diagrama). P10
- [ ] **B21 (P0)** Script que roda o pipeline sobre o dataset e reporta, contra o gabarito: acurácia por tipo de critério, falsos erros, erros detectados, erros sinalizados, erros perdidos. Deve reproduzir as Tabelas 3–5 do artigo.
- [ ] **B22 (P1)** Guardar em cada execução: versão do checklist, modelo, prompts (hash), número de execuções, limiar, duração por etapa.
- [ ] **B23 (P1)** Ampliar o dataset com diagramas do corpus à medida que a Fase 0 avança — outros processos, outros tipos de erro. R12

## E3 — Contratos e motor de pontuação

- [ ] **B30 (P0)** `criterion_id` passa a ser o código do checklist (`SI1`, `BP3`…), não `syntax_1`. R6
- [ ] **B31 (P0)** Evidência referencia elementos por ID (lista), não por texto livre. R6
- [ ] **B32 (P1)** Novos campos: origem do apontamento (`regra` | `llm`), votos por execução, versão do checklist. R6
- [ ] **B33 (P0)** Extrair o motor de pontuação para módulo próprio, puro e sem LLM, recebendo checklist + status confirmados. Hoje está dividido entre os Agentes 2 e 3.
- [ ] **B34 (P0)** Definir e documentar a regra de pesos (teto por categoria × penalidade absoluta) de forma que sobreviva ao checklist hierarquizado. R7
- [ ] **B35 (P1)** Checklist versionado como dado (id + versão), com validação na carga: soma das penalidades por categoria, códigos únicos, tipos válidos. R7, P11

## E4 — Ingestão e percepção

O maior épico. Bloqueado em parte por B01.

- [?] **B40 (P0)** Modelo interno de diagrama (elementos tipados com ID, fluxos, piscinas/raias com pertencimento, coordenadas quando houver). P3, P4
- [?] **B41 (P0)** Leitor de XML BPMN 2.0 → modelo interno. P3
- [ ] **B42 (P1)** Adaptar o leitor de LucidChart para produzir o modelo interno (necessário enquanto o corpus estiver nesse formato).
- [ ] **B43 (P0)** Portar as regras estruturais de `preprocessing.py` para operar sobre o modelo interno, não sobre shapes do LucidChart. R3
- [ ] **B44 (P0)** Corrigir as regras com falha conhecida: BP3 (falso erro), L4 (não detecta desconexão), SI6 (não avalia posição). Reclassificar para `llm` as que não são decidíveis por estrutura. R8
- [ ] **B45 (P0)** Percepção por LLM para critérios interpretativos e semiestruturais, com saída estruturada por critério (status + IDs dos elementos + justificativa). R1
- [ ] **B46 (P0)** Critérios de proposta (P1–P5) comparam de fato com o enunciado; até lá, devolver `nao_avaliado` em vez de `cumprido`. R4
- [ ] **B47 (P1)** Piloto multimodal: imagem do diagrama para os critérios visuais (L1–L3, SE4, BP9). 
- [ ] **B48 (P1)** Coordenadas do XML (BPMN DI) para resolver por regra o que for possível de layout: cruzamento de linhas, sentido do fluxo, pertencimento a raia.

## E5 — Confiança

Depende de B45.

- [ ] **B50 (P0)** Executar a percepção N vezes por diagrama e calcular a confiança pela concordância entre execuções. N e limiar configuráveis. R2
- [ ] **B51 (P1)** Definir a política para apontamentos vindos de regra determinística (não têm variação entre execuções). R8
- [ ] **B52 (P1)** Experimento de calibração na bancada (E2): varrer N e limiar; medir erros perdidos × carga de revisão. Entregável da Fase 3.
- [ ] **B53 (P1)** Remover planejamento e laço de reflexão do Agente 2 depois que B50 estiver medido contra a versão atual. R10
- [?] **B54 (P2)** Modo LLM-as-a-judge (pontuação direta pelo LLM) como condição de comparação da Fase 5. Em análise na proposta.

## E6 — Feedback

- [ ] **B60 (P1)** Usar a frase de feedback pré-escrita do checklist como âncora da geração. R14
- [ ] **B61 (P1)** Feedback gerado só a partir de erros **confirmados** na revisão; estrutura explícita: problema, critério violado, próximo passo.
- [ ] **B62 (P1)** Avaliador pode editar o feedback antes da entrega; a edição é registrada.
- [ ] **B63 (P2)** Suporte à rubrica de qualidade do feedback (correção, completude, acionabilidade, tom formativo) com exportação às cegas quanto à condição. P7

## E7 — Aplicação multiusuário

Bloqueado por B02.

- [ ] **B70 (P0)** Pipeline como biblioteca chamável em processo, sem subprocessos, sem `input()`, sem arquivos de nome fixo. R11
- [?] **B71 (P0)** API + persistência: exercícios, submissões, execuções, apontamentos, revisões, feedbacks. P14
- [ ] **B72 (P0)** Execução assíncrona com fila (N execuções de LLM por diagrama não cabem em uma requisição).
- [?] **B73 (P0)** Autenticação e papéis. P5, P6
- [ ] **B74 (P0)** Anonimização na entrada: nenhum dado identificável de estudante é armazenado junto do diagrama ou enviado ao LLM. R13
- [ ] **B75 (P1)** Envio em lote (uma turma inteira por exercício).

## E8 — Interface de revisão instrumentada

A interface é o instrumento de medida da pesquisa.

- [ ] **B80 (P0)** Tela de revisão: diagrama renderizado ao lado da lista de apontamentos, itens sinalizados primeiro, elemento destacado ao selecionar o item.
- [ ] **B81 (P0)** Ações por apontamento: confirmar, corrigir, descartar — e **adicionar erro não percebido**. R5
- [ ] **B82 (P0)** Registro de eventos: tempo por diagrama, cada intervenção (antes/depois/motivo), itens sinalizados × não sinalizados. R9
- [ ] **B83 (P1)** Exportação dos registros em formato pronto para a análise estatística (α, κ, ICC, tempo).
- [ ] **B84 (P1)** Tela de gestão: exercícios, enunciados, versões do checklist, parâmetros (N, limiar, modelo).
- [?] **B85 (P2)** Visão do estudante ou exportação do feedback. P5
- [?] **B86 (P2)** Modo painel: especialistas anotam erros de forma independente, com adjudicação. P7

## E9 — Deploy e operação

- [?] **B90 (P0)** Definir e provisionar o ambiente. P9
- [ ] **B91 (P0)** Segredos fora do repositório; cópia de segurança do banco (os registros são dados de pesquisa).
- [ ] **B92 (P1)** Controle de custo de LLM: limite por execução, cache, acompanhamento de gasto.
- [ ] **B93 (P1)** Ensaio completo com diagramas do corpus antes de 2027.1.

---

## EC — Módulo de modelo de contexto (disciplina Contexto Computacional)

Branch `feat/modelo-contexto`. Módulo `agents/context/`, ligado por `--contexto on` (padrão `off` = comportamento anterior).

- [x] **BC1** Modelo de contexto: `ContextoExercicio`, `ContextoArtefato`, `QoC`, `PacoteContexto` (`agents/context/modelo.py`).
- [x] **BC2** Aquisição: elevação do JSON Lucidchart (papéis, tipo de fluxo, piscinas colapsadas, classes não BPMN) e QoC calculada da entrada (`aquisicao.py`).
- [x] **BC3** Raciocínio: regras RC1–RC6 aplicadas no Agente 1 antes do caminho original (`raciocinio.py`). Mitiga R4 (P1–P5 comparados com o exercício) e parte de R8 (BP3, L4, SI6).
- [x] **BC4** Disseminação: `BPMNContext.json` e seção de contexto no prompt do Agente 2; observações marcadas com a regra de origem (parte de R6c).
- [x] **BC5** Metadados do exercício P1 (`evaluation/dataset/contexto/P1.json`) e testes (`agents/context/test_context.py`).
- [x] **BC6** Medição antes × depois contra o gabarito (`evaluation/contexto/`).
- [ ] **BC7 (P1)** Metadados de contexto para os demais exercícios do corpus (Fase 0 da pesquisa). Sem eles, as regras RC5 não se aplicam.
- [ ] **B18 (P0)** `claude-sonnet-4-5` foi aposentado em 2026-11-30; modelos novos recusam `temperature`. Definir o modelo padrão no `.env.example` e decidir se `LLM_OMIT_TEMPERATURE=1` vira padrão. O limite efetivo de 4096 tokens truncava a resposta do Agente 2 (os últimos critérios recebiam confiança 0,001); `LLM_MAX_TOKENS` contorna, mas o padrão precisa subir ou o Agente 2 precisa dividir a chamada.
- [ ] **B19 (P1)** Completar o lote de `evaluation/contexto/` (5 execuções por diagrama e condição) quando houver crédito: `rodar_lote.sh` e `comparar.py`.
- [ ] **B20 (P2)** SI13 (tarefa em uma única raia) depende da raia por elemento e deveria entrar na RC1, como SI15 e SE4; o Agente 2 apontou isso nas execuções com contexto.

## Concluído

- [x] **B11 (P1)** Caminhos padrão de `main.py` e exemplos do README, `docker/README.md`, docker-compose e README do Agente 3 apontam para os arquivos atuais (`P1-*`, `Checklist.csv`). R14 — 2026-11-18, não commitado.

---

## Regras de manutenção

1. Atualize o estado do item **no mesmo commit** do trabalho. Ajuste a data no topo.
2. Item concluído: marque `[x]`, mova para "Concluído" com data e commit. Se mudou o estado do sistema, atualize o CONTEXT.md.
3. Tarefa nova descoberta no meio do trabalho: acrescente no épico certo com o próximo ID livre. Não reutilize IDs.
4. Pergunta respondida: troque `[?]` por `[ ]` e registre a decisão na seção 8 do CONTEXT.md.
5. Cada item deve ser verificável: alguém consegue dizer se está pronto olhando o código ou rodando algo.
