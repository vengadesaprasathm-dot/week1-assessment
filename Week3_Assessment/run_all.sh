#!/usr/bin/env bash
# Usage:  pip install -r requirements.txt ; export ANTHROPIC_API_KEY=...  (optional) ; bash run_all.sh
set -e
(cd task1_data_audit && python make_raw_data.py && python audit_and_model.py)
(cd task2_semantic_search && python semantic_search.py)
(cd task3_tokens_cost_llm && python llm_experiments.py)
