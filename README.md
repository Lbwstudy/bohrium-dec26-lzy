# Bohrium AI Product Challenge (Dec 2026) — 庐州月 (lzy)

45 independent scientific agent skills (`l01`–`l45`) built with an **Expert Decision-Tree + Lightweight Verifier + Contract Template** architecture.

## Verification
- `run_lzy_45_e2e.py`: **45/45 PASS**
- `verify_all_submissions.py`: **137/137 PASS** (`yaml.safe_load` + Harbor text-only compliance)

## Skill Index (45 Tasks)
| Package | Entry | Architecture |
| :--- | :--- | :--- |
| `l01_data_cleaning` | [SKILL.md](./l01_data_cleaning/SKILL.md) | `checklists/decision_tree.md` + `engine/verifier.py` |
| `l02_stat_analysis` | [SKILL.md](./l02_stat_analysis/SKILL.md) | `checklists/decision_tree.md` + `engine/verifier.py` |
| `l03_data_viz` | [SKILL.md](./l03_data_viz/SKILL.md) | `checklists/decision_tree.md` + `engine/verifier.py` |
| `l04_multistep_data_agent` | [SKILL.md](./l04_multistep_data_agent/SKILL.md) | `checklists/decision_tree.md` + `engine/verifier.py` |
| `l05_exp_anomaly_interp` | [SKILL.md](./l05_exp_anomaly_interp/SKILL.md) | `checklists/decision_tree.md` + `engine/verifier.py` |
| `l06_lit_data_standardize` | [SKILL.md](./l06_lit_data_standardize/SKILL.md) | `checklists/decision_tree.md` + `engine/verifier.py` |
| `l07_formula_math_reasoning` | [SKILL.md](./l07_formula_math_reasoning/SKILL.md) | `checklists/decision_tree.md` + `engine/verifier.py` |
| `l08_paper_repro_verify` | [SKILL.md](./l08_paper_repro_verify/SKILL.md) | `checklists/decision_tree.md` + `engine/verifier.py` |
| `l09_exp_param_optim` | [SKILL.md](./l09_exp_param_optim/SKILL.md) | `checklists/decision_tree.md` + `engine/verifier.py` |
| `l10_exp_protocol_design` | [SKILL.md](./l10_exp_protocol_design/SKILL.md) | `checklists/decision_tree.md` + `engine/verifier.py` |
| `l11_exp_feasibility_eval` | [SKILL.md](./l11_exp_feasibility_eval/SKILL.md) | `checklists/decision_tree.md` + `engine/verifier.py` |
| `l12_multi_db_search` | [SKILL.md](./l12_multi_db_search/SKILL.md) | `checklists/decision_tree.md` + `engine/verifier.py` |
| `l13_latest_lit_tracking` | [SKILL.md](./l13_latest_lit_tracking/SKILL.md) | `checklists/decision_tree.md` + `engine/verifier.py` |
| `l14_lit_screen_rank` | [SKILL.md](./l14_lit_screen_rank/SKILL.md) | `checklists/decision_tree.md` + `engine/verifier.py` |
| `l15_search_coverage_audit` | [SKILL.md](./l15_search_coverage_audit/SKILL.md) | `checklists/decision_tree.md` + `engine/verifier.py` |
| `l16_patent_tech_search` | [SKILL.md](./l16_patent_tech_search/SKILL.md) | `checklists/decision_tree.md` + `engine/verifier.py` |
| `l17_lit_quality_eval` | [SKILL.md](./l17_lit_quality_eval/SKILL.md) | `checklists/decision_tree.md` + `engine/verifier.py` |
| `l18_multidoc_compare` | [SKILL.md](./l18_multidoc_compare/SKILL.md) | `checklists/decision_tree.md` + `engine/verifier.py` |
| `l19_systematic_review` | [SKILL.md](./l19_systematic_review/SKILL.md) | `checklists/decision_tree.md` + `engine/verifier.py` |
| `l20_deep_research_synth` | [SKILL.md](./l20_deep_research_synth/SKILL.md) | `checklists/decision_tree.md` + `engine/verifier.py` |
| `l21_topic_novelty_eval` | [SKILL.md](./l21_topic_novelty_eval/SKILL.md) | `checklists/decision_tree.md` + `engine/verifier.py` |
| `l22_frontier_trend_analysis` | [SKILL.md](./l22_frontier_trend_analysis/SKILL.md) | `checklists/decision_tree.md` + `engine/verifier.py` |
| `l23_file_ingest_version` | [SKILL.md](./l23_file_ingest_version/SKILL.md) | `checklists/decision_tree.md` + `engine/verifier.py` |
| `l24_classify_name_dedup` | [SKILL.md](./l24_classify_name_dedup/SKILL.md) | `checklists/decision_tree.md` + `engine/verifier.py` |
| `l25_annotation_organize` | [SKILL.md](./l25_annotation_organize/SKILL.md) | `checklists/decision_tree.md` + `engine/verifier.py` |
| `l26_source_linked_qa` | [SKILL.md](./l26_source_linked_qa/SKILL.md) | `checklists/decision_tree.md` + `engine/verifier.py` |
| `l27_nanopublications` | [SKILL.md](./l27_nanopublications/SKILL.md) | `checklists/decision_tree.md` + `engine/verifier.py` |
| `l28_lit_knowledge_graph` | [SKILL.md](./l28_lit_knowledge_graph/SKILL.md) | `checklists/decision_tree.md` + `engine/verifier.py` |
| `l29_sci_figure_interp` | [SKILL.md](./l29_sci_figure_interp/SKILL.md) | `checklists/decision_tree.md` + `engine/verifier.py` |
| `l30_argument_consistency` | [SKILL.md](./l30_argument_consistency/SKILL.md) | `checklists/decision_tree.md` + `engine/verifier.py` |
| `l31_method_stat_review` | [SKILL.md](./l31_method_stat_review/SKILL.md) | `checklists/decision_tree.md` + `engine/verifier.py` |
| `l32_citation_fact_audit` | [SKILL.md](./l32_citation_fact_audit/SKILL.md) | `checklists/decision_tree.md` + `engine/verifier.py` |
| `l33_academic_compliance` | [SKILL.md](./l33_academic_compliance/SKILL.md) | `checklists/decision_tree.md` + `engine/verifier.py` |
| `l34_paper_writing_from_mat` | [SKILL.md](./l34_paper_writing_from_mat/SKILL.md) | `checklists/decision_tree.md` + `engine/verifier.py` |
| `l35_remove_defensive_hedge` | [SKILL.md](./l35_remove_defensive_hedge/SKILL.md) | `checklists/decision_tree.md` + `engine/verifier.py` |
| `l36_discussion_hedge_prevent` | [SKILL.md](./l36_discussion_hedge_prevent/SKILL.md) | `checklists/decision_tree.md` + `engine/verifier.py` |
| `l37_bilingual_terminology` | [SKILL.md](./l37_bilingual_terminology/SKILL.md) | `checklists/decision_tree.md` + `engine/verifier.py` |
| `l38_ai_context_judge` | [SKILL.md](./l38_ai_context_judge/SKILL.md) | `checklists/decision_tree.md` + `engine/verifier.py` |
| `l39_ai_faithful_rewrite` | [SKILL.md](./l39_ai_faithful_rewrite/SKILL.md) | `checklists/decision_tree.md` + `engine/verifier.py` |
| `l40_writing_boundary_switch` | [SKILL.md](./l40_writing_boundary_switch/SKILL.md) | `checklists/decision_tree.md` + `engine/verifier.py` |
| `l41_series_style_unify` | [SKILL.md](./l41_series_style_unify/SKILL.md) | `checklists/decision_tree.md` + `engine/verifier.py` |
| `l42_diagram_arrow_layout` | [SKILL.md](./l42_diagram_arrow_layout/SKILL.md) | `checklists/decision_tree.md` + `engine/verifier.py` |
| `l43_local_edit_version_guard` | [SKILL.md](./l43_local_edit_version_guard/SKILL.md) | `checklists/decision_tree.md` + `engine/verifier.py` |
| `l44_fig_text_bilingual_fix` | [SKILL.md](./l44_fig_text_bilingual_fix/SKILL.md) | `checklists/decision_tree.md` + `engine/verifier.py` |
| `l45_curve_digitize_redraw` | [SKILL.md](./l45_curve_digitize_redraw/SKILL.md) | `checklists/decision_tree.md` + `engine/verifier.py` |
