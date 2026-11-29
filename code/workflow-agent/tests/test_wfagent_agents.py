"""The research and code-review agents and their four tools. Offline: the model is the `fake` chat kind."""

import json

import pytest

from frugalai_common.chat import make_chat
from frugalai_common.llm import ScriptedChat
from wfagent import config
from wfagent.agents import (CodeReviewAgent, ResearchAgent, assess_severity, calculator, make_agent_chat,
                            python_syntax_checker, text_summarizer, word_counter)

GOOD = '''
def fibonacci(n: int) -> list:
    """Fibonacci sequence, n terms."""
    seq = [0, 1]
    while len(seq) < n:
        seq.append(seq[-1] + seq[-2])
    return seq[:n]
'''
BUGGY = "def calculate_average(numbers)\n    total = sum(numbers\n    return total / len(numbers)\n"
SCRIPT = "x = 1\ny = 2\nz = x + y\nprint(z)\nw = z * 2\nprint(w)\n"


def fake(replies):
    return make_chat({"kind": "fake", "replies": replies})


# ------------------------------------------------------------------ calculator
@pytest.mark.parametrize("expr, value", [
    ("2 + 3 * 4", "14"), ("sqrt(144) + pow(3, 2)", "21.0"), ("-(2 ** 10)", "-1024"), ("round(pi, 2)", "3.14"),
    ("max(1, 7, 3) % 4", "3"), ("10 // 3", "3"),
])
def test_calculator_does_arithmetic(expr, value):
    assert calculator(expr) == "Result: " + value


@pytest.mark.parametrize("expr", [
    "__import__('os').system('echo hi')", "open('x.txt')", "(1).__class__", "[x for x in range(3)]",
    "abs.__self__", "lambda: 1", "'a' * 3", "9 ** 9 ** 9", "pow(10, 100000)", "1 / 0", "sqrt(-1)", "1 +",
    "True + 1", "x" * 300,
])
def test_calculator_refuses_anything_but_arithmetic(expr):
    assert calculator(expr).startswith("Error evaluating expression")


# ------------------------------------------------------------------ the other tools
def test_word_counter():
    out = json.loads(word_counter("Hello world. This is a test sentence!"))
    assert out == {"words": 7, "sentences": 2, "characters": 37, "avg_word_length": 5.3}


def test_python_syntax_checker_reports_counts_and_errors_without_running_the_code():
    ok = json.loads(python_syntax_checker(GOOD))
    assert ok["status"] == "valid" and ok["functions"] == 1 and ok["classes"] == 0
    bad = json.loads(python_syntax_checker(BUGGY))
    assert bad["status"] == "syntax_error" and bad["line"] == 1


def test_text_summarizer_keeps_first_middle_and_last_long_sentences():
    sents = ["Sentence number %d is long enough to be kept by the filter" % i for i in range(5)]
    out = text_summarizer(". ".join(sents) + ".")
    assert out.startswith(sents[0]) and sents[2] in out and out.endswith(sents[4] + ".")
    assert text_summarizer("Too short.") == "Too short."


# ------------------------------------------------------------------ research agent
def test_research_agent_runs_plan_research_synthesize_in_order():
    chat = fake(["1. a\n2. b\n3. c", "fact one", "the report"])
    out = ResearchAgent(chat=chat).run("quantised models")
    assert (out["research_plan"], out["gathered_info"], out["final_report"]) == ("1. a\n2. b\n3. c", "fact one",
                                                                                  "the report")
    assert out["step_count"] == 3 and chat.calls == 3
    assert "quantised models" in chat.prompts[0] and "1. a" in chat.prompts[1] and "fact one" in chat.prompts[2]


# ------------------------------------------------------------------ code review agent
@pytest.mark.parametrize("code, severity", [(GOOD, "pass"), (SCRIPT, "minor"), (BUGGY, "major")])
def test_code_review_branches_on_the_syntax_check(code, severity):
    chat = fake(["feedback"])
    out = CodeReviewAgent(chat=chat).run(code)
    assert out["severity"] == severity and out["review_feedback"] == "feedback" and chat.calls == 1
    assert out["suggestions"] == ("No major issues found." if severity == "pass" else "feedback")
    if severity == "major":
        assert "syntax_error" in chat.prompts[0]


def test_assess_severity_falls_back_to_minor_on_unreadable_input():
    assert assess_severity("not json") == "minor"


# ------------------------------------------------------------------ the model comes from config.yaml
def test_the_agents_model_comes_from_the_llm_section():
    s = config.load_settings()
    s["llm"] = {**s["llm"], "kind": "fake"}
    assert isinstance(make_agent_chat(s), ScriptedChat)
    agent = ResearchAgent(settings=s)
    assert agent.max_tokens == s["agents"]["research_max_tokens"]


def test_command_line_runs_both_agents_offline(tmp_path, capsys):
    from wfagent.__main__ import main

    main(["--fake", "research", "small models"])
    src = tmp_path / "bad.py"
    src.write_text(BUGGY, encoding="utf-8")
    main(["--fake", "review", str(src)])
    out = capsys.readouterr().out
    assert "== final_report" in out and "severity: major" in out
