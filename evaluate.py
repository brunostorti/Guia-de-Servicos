"""Mede exact match de decisão+citação em fixtures sintéticas fixas."""
import json
from pathlib import Path
from guide import answer

cases = json.loads(Path(__file__).with_name("eval_cases.json").read_text(encoding="utf-8"))
passed = 0
for question, expected in cases:
    result = answer(question)
    citations = [citation["id"] for citation in result["citations"]]
    expected_citations = [] if expected is None else [expected]
    expected_status = "recusa" if expected is None else "respondida"
    grounding = all(c["evidence"] == result["answer"] for c in result["citations"])
    ok = citations == expected_citations and result["status"] == expected_status and grounding
    passed += ok
    print(f"{'OK' if ok else 'FALHA'} | {question} | {citations or result['reason']}")
print(f"\n{passed}/{len(cases)} casos corretos (8 respondíveis, 8 recusáveis).")
raise SystemExit(0 if passed == len(cases) else 1)
