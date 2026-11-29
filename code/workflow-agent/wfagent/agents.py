"""Two more graph patterns on a small local model: a linear research pipeline and a review that branches on a code
check. Ported from the former AIOOLL repo's agents module; the model is now any chat model from
`frugalai_common.chat.make_chat` (LM Studio by default, a .gguf inside this program, or a fake), not Ollama.

    agent = ResearchAgent()                    # the model comes from config.yaml (llm section)
    out = agent.run("quantised language models")
    out["research_plan"], out["gathered_info"], out["final_report"]

    review = CodeReviewAgent().run(source)     # plain code decides the branch; the model only writes the feedback
    review["severity"]                         # "pass" | "minor" | "major"

The four tools are plain functions (no model): calculator, word_counter, python_syntax_checker, text_summarizer.
The calculator parses the expression and evaluates only numbers, arithmetic and a fixed list of math functions; it
never calls eval().
"""

import ast
import json
import math
import operator
import time
from typing import Optional, TypedDict

from langgraph.graph import END, StateGraph

from . import config

# ---------------------------------------------------------------------------------------------------------- tools
_BIN_OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv,
            ast.FloorDiv: operator.floordiv, ast.Mod: operator.mod, ast.Pow: operator.pow}
_UNARY_OPS = {ast.UAdd: operator.pos, ast.USub: operator.neg}
_FUNCTIONS = {"abs": abs, "round": round, "min": min, "max": max, "pow": pow, "sqrt": math.sqrt, "log": math.log,
              "log10": math.log10, "exp": math.exp, "sin": math.sin, "cos": math.cos, "tan": math.tan}
_CONSTANTS = {"pi": math.pi, "e": math.e}
MAX_EXPRESSION_CHARS = 200
MAX_EXPONENT = 1000          # 9**9**9 would hang the machine; no sensible question needs more


def _evaluate(node):
    if isinstance(node, ast.Expression):
        return _evaluate(node.body)
    if isinstance(node, ast.Constant) and type(node.value) in (int, float):
        return node.value
    if isinstance(node, ast.Name) and node.id in _CONSTANTS:
        return _CONSTANTS[node.id]
    if isinstance(node, ast.UnaryOp) and type(node.op) in _UNARY_OPS:
        return _UNARY_OPS[type(node.op)](_evaluate(node.operand))
    if isinstance(node, ast.BinOp) and type(node.op) in _BIN_OPS:
        left, right = _evaluate(node.left), _evaluate(node.right)
        if isinstance(node.op, ast.Pow) and abs(right) > MAX_EXPONENT:
            raise ValueError("exponent larger than %d" % MAX_EXPONENT)
        return _BIN_OPS[type(node.op)](left, right)
    if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in _FUNCTIONS
            and not node.keywords):
        args = [_evaluate(a) for a in node.args]
        if node.func.id == "pow" and len(args) >= 2 and abs(args[1]) > MAX_EXPONENT:
            raise ValueError("exponent larger than %d" % MAX_EXPONENT)
        return _FUNCTIONS[node.func.id](*args)
    raise ValueError("not allowed: %s" % ast.dump(node)[:60])


def calculator(expression: str) -> str:
    """Evaluate an arithmetic expression: numbers, + - * / // % **, pi, e and a fixed list of math functions."""
    try:
        if len(expression) > MAX_EXPRESSION_CHARS:
            raise ValueError("expression longer than %d characters" % MAX_EXPRESSION_CHARS)
        return "Result: %s" % _evaluate(ast.parse(expression.strip(), mode="eval"))
    except (SyntaxError, ValueError, TypeError, ZeroDivisionError, OverflowError, RecursionError) as e:
        return "Error evaluating expression: %s" % e


def word_counter(text: str) -> str:
    """Count words, sentences and characters in text (JSON)."""
    words = len(text.split())
    sentences = text.count(".") + text.count("!") + text.count("?")
    chars = len(text)
    return json.dumps({"words": words, "sentences": max(1, sentences), "characters": chars,
                       "avg_word_length": round(chars / max(1, words), 1)})


def python_syntax_checker(code: str) -> str:
    """Parse Python code (never run it) and report syntax errors or counts of functions, classes and imports (JSON)."""
    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        return json.dumps({"status": "syntax_error", "message": str(e), "line": e.lineno})
    nodes = list(ast.walk(tree))
    return json.dumps({
        "status": "valid",
        "functions": sum(isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) for n in nodes),
        "classes": sum(isinstance(n, ast.ClassDef) for n in nodes),
        "imports": sum(isinstance(n, (ast.Import, ast.ImportFrom)) for n in nodes),
        "lines": len(code.splitlines()),
    })


def text_summarizer(text: str) -> str:
    """Extractive summary without a model: the first, middle and last of the longer sentences."""
    sentences = [s.strip() for s in text.replace("\n", " ").split(".") if len(s.strip()) > 30]
    if not sentences:
        return text.strip()           # too short to filter: return as it is
    if len(sentences) <= 3:
        return ". ".join(sentences)
    return ". ".join([sentences[0], sentences[len(sentences) // 2], sentences[-1]]) + "."


TOOLS = {"calculator": calculator, "word_counter": word_counter, "python_syntax_checker": python_syntax_checker,
         "text_summarizer": text_summarizer}


# ---------------------------------------------------------------------------------------------------------- model
def make_agent_chat(settings: Optional[dict] = None):
    """The chat model for the agents, from the llm section of config.yaml (environment overrides included)."""
    from frugalai_common.chat import make_chat

    return make_chat(config.llm_settings(settings))


class _Agent:
    section = ""

    def __init__(self, chat=None, settings: Optional[dict] = None, max_tokens: Optional[int] = None):
        """Every argument is optional; by default the model comes from config.yaml. Tests pass a fake `chat`."""
        self.settings = settings or config.SETTINGS
        self.chat = chat if chat is not None else make_agent_chat(self.settings)
        self.max_tokens = max_tokens or self.settings["agents"][self.section]
        self.graph = self._build_graph()

    def ask(self, prompt: str) -> str:
        return self.chat.chat("You are a concise assistant running on a small local model.", prompt,
                              max_tokens=self.max_tokens).strip()

    def _build_graph(self):
        raise NotImplementedError


# ---------------------------------------------------------------------------------------------------------- research
class ResearchState(TypedDict):
    topic: str
    research_plan: str
    gathered_info: str
    final_report: str
    step_count: int


class ResearchAgent(_Agent):
    """Linear graph: plan -> research -> synthesize. Every step is a model call; there are no tools and no retrieval,
    so the "facts" are whatever the model remembers and must be checked by a person."""

    section = "research_max_tokens"

    def _plan(self, state: ResearchState) -> dict:
        plan = self.ask("Create a brief 3-point research plan for:\nTopic: %s\n\nFormat:\n1. [First aspect to "
                        "investigate]\n2. [Second aspect to investigate]\n3. [Key question to answer]\n\nKeep it under "
                        "100 words." % state["topic"])
        return {"research_plan": plan, "step_count": state["step_count"] + 1}

    def _research(self, state: ResearchState) -> dict:
        info = self.ask("Based on this research plan, give 3 key facts or insights. Be specific. Under 150 words.\n\n"
                        "Topic: %s\nPlan: %s" % (state["topic"], state["research_plan"]))
        return {"gathered_info": info, "step_count": state["step_count"] + 1}

    def _synthesize(self, state: ResearchState) -> dict:
        report = self.ask("Write a 2-paragraph mini-report (overview, then key takeaways), under 200 words.\n\n"
                          "Topic: %s\nInformation: %s" % (state["topic"], state["gathered_info"]))
        return {"final_report": report, "step_count": state["step_count"] + 1}

    def _build_graph(self):
        g = StateGraph(ResearchState)
        g.add_node("plan", self._plan)
        g.add_node("research", self._research)
        g.add_node("synthesize", self._synthesize)
        g.set_entry_point("plan")
        g.add_edge("plan", "research")
        g.add_edge("research", "synthesize")
        g.add_edge("synthesize", END)
        return g.compile()

    def run(self, topic: str) -> dict:
        t0 = time.time()
        out = self.graph.invoke(ResearchState(topic=topic, research_plan="", gathered_info="", final_report="",
                                              step_count=0))
        return {**out, "latency_s": time.time() - t0}


# ---------------------------------------------------------------------------------------------------------- review
class CodeReviewState(TypedDict):
    code: str
    language: str
    syntax_check: str
    severity: str          # "pass" | "minor" | "major"
    review_feedback: str
    suggestions: str
    step_count: int


def assess_severity(syntax_check: str) -> str:
    """Plain code picks the branch: a syntax error is major; more than five lines with no function is minor."""
    try:
        data = json.loads(syntax_check)
    except (TypeError, ValueError):
        return "minor"
    if data.get("status") == "syntax_error":
        return "major"
    if data.get("functions", 0) == 0 and data.get("lines", 0) > 5:
        return "minor"
    return "pass"


class CodeReviewAgent(_Agent):
    """Conditional graph: syntax_check (code) -> pass | minor | major review (model). Only Python is checked."""

    section = "review_max_tokens"
    MAX_CODE_CHARS = 500   # what the model sees of the code; small models lose track of long inputs

    def _syntax_check(self, state: CodeReviewState) -> dict:
        return {"syntax_check": python_syntax_checker(state["code"]), "step_count": state["step_count"] + 1}

    def _route(self, state: CodeReviewState) -> str:
        return assess_severity(state["syntax_check"])

    def _review(self, severity: str, prompt: str, state: CodeReviewState, suggestions: Optional[str] = None) -> dict:
        feedback = self.ask(prompt)
        return {"severity": severity, "review_feedback": feedback,
                "suggestions": feedback if suggestions is None else suggestions, "step_count": state["step_count"] + 1}

    def _pass_review(self, state: CodeReviewState) -> dict:
        return self._review("pass", "This Python code looks good. Give a 2-sentence positive review:\n"
                            + state["code"][:self.MAX_CODE_CHARS], state, "No major issues found.")

    def _minor_review(self, state: CodeReviewState) -> dict:
        return self._review("minor", "Review this Python code and suggest 2-3 minor improvements:\n"
                            + state["code"][:self.MAX_CODE_CHARS], state)

    def _major_review(self, state: CodeReviewState) -> dict:
        return self._review("major", "This Python code has errors. Syntax check: %s\nCode:\n%s\n\nGive specific fix "
                            "instructions." % (state["syntax_check"], state["code"][:self.MAX_CODE_CHARS]), state)

    def _build_graph(self):
        g = StateGraph(CodeReviewState)
        g.add_node("syntax_check", self._syntax_check)
        g.add_node("pass_review", self._pass_review)
        g.add_node("minor_review", self._minor_review)
        g.add_node("major_review", self._major_review)
        g.set_entry_point("syntax_check")
        g.add_conditional_edges("syntax_check", self._route,
                                {"pass": "pass_review", "minor": "minor_review", "major": "major_review"})
        for node in ("pass_review", "minor_review", "major_review"):
            g.add_edge(node, END)
        return g.compile()

    def run(self, code: str, language: str = "python") -> dict:
        t0 = time.time()
        out = self.graph.invoke(CodeReviewState(code=code, language=language, syntax_check="", severity="",
                                                review_feedback="", suggestions="", step_count=0))
        return {**out, "latency_s": time.time() - t0}
