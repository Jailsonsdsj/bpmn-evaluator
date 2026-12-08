#!/bin/bash
# Executa o pipeline N vezes, sem pausa, com o módulo de contexto ligado ou desligado,
# e copia as saídas para evaluation/contexto/{com_contexto,sem_contexto} com nomes padronizados.
#
# uso: evaluation/contexto/rodar_lote.sh <on|off> <OK|NOTOK> [N=5] [inicio=1]
#
# Variáveis de ambiente usadas nas execuções do relatório (além da chave em .env):
#   MODEL_NAME=claude-sonnet-5-5 LLM_PROVIDER=anthropic LLM_OMIT_TEMPERATURE=1 LLM_MAX_TOKENS=16000
set -u
cd "$(dirname "$0")/../.."
modo=$1; diag=$2; n=${3:-5}; ini=${4:-1}
dest=evaluation/contexto/$([ "$modo" = on ] && echo com_contexto || echo sem_contexto)
mkdir -p "$dest"
for i in $(seq "$ini" $((ini + n - 1))); do
  tmp=$(mktemp -d)
  .venv/bin/python main.py --diagram "evaluation/dataset/P1-${diag}_1.json" --checklist evaluation/dataset/Checklist.csv \
    --enunciado "evaluation/dataset/P1-Instruções.txt" --output "$tmp" --contexto "$modo" --sem-pausa > "$tmp/log.txt" 2>&1
  rc=$?
  echo "$modo $diag exec$i rc=$rc"
  if [ $rc -eq 0 ]; then
    for k in Evidence Assessment Feedback; do cp "$tmp/BPMN$k.json" "$dest/BPMN${k}_exec${i}_${diag}.json"; done
    cp "$tmp/BPMNFeedback.md" "$dest/BPMNFeedback_exec${i}_${diag}.md"
    [ -f "$tmp/BPMNContext.json" ] && cp "$tmp/BPMNContext.json" "$dest/BPMNContext_exec${i}_${diag}.json"
  else
    tail -5 "$tmp/log.txt"
  fi
  rm -rf "$tmp"
done
