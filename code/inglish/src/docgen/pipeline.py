"""Main translation pipeline, orchestrates all three tiers."""

from dataclasses import dataclass
from typing import Dict, List, Optional

from docgen.term_extractor import TermExtractor
from docgen.translator import LLMTranslator
from shared import config as settings


@dataclass
class TranslationConfig:
    """
    Configuration for the translation pipeline.

    rules_only: term guarding only, no model (the baseline).
    llm:        an `llm` section for frugalai_common.chat.make_chat; None means the one in config.yaml.
    """
    domain:          str            = "programming"
    target_language: str            = "hi"           # "hi" = Hindi, "mr" = Marathi
    rules_only:      bool           = False
    llm:             Optional[dict] = None


class InglishtranslationPipeline:
    """
    Three-tier Inglish translation pipeline.

    Tier 1, Term Extraction & Guarding  (TermExtractor)
    Tier 2, LLM Translation             (LLMTranslator, local model)
    Tier 3, Script output               (handled inside LLMTranslator prompt)

    Output keys:
        original_english       , unchanged input
        intermediate_bracketed , input with [guarded terms]
        hinglish_roman         , code-mixed Roman script output
        hinglish_devanagari    , code-mixed Devanagari script output
        metadata               , domain, model, extracted terms, etc.
    """

    def __init__(self, config: TranslationConfig):
        self.config = config

        # Tier 1
        self.term_extractor = TermExtractor(config.domain)

        # Tier 2
        self.translator = None
        if not config.rules_only:
            self.translator = LLMTranslator(config.target_language, chat=settings.make_llm(config.llm))

    # ------------------------------------------------------------------
    # Public interface
    # ------------------------------------------------------------------

    def translate(self, text: str, verbose: bool = False) -> Dict:
        """
        Translate a single English sentence to Inglish.

        Args:
            text:    English input text.
            verbose: Print each pipeline stage to stdout.

        Returns:
            Translation result dictionary.
        """
        if verbose:
            print(f"[1] Input:       {text}")

        # Tier 1, extract and guard terms
        terms = self.term_extractor.extract_terms(text)
        if verbose:
            print(f"[2] Terms ({len(terms)}): {[t[0] for t in terms]}")

        guarded = self.term_extractor.guard_terms(text, terms)
        if verbose:
            print(f"[3] Guarded:     {guarded}")

        # Tier 2, LLM translation (skipped in baseline/rule-only mode)
        if self.translator is None:
            translated = {"roman": guarded, "devanagari": guarded}
        else:
            translated = self.translator.translate(guarded)
        if verbose:
            print(f"[4] Roman:       {translated['roman']}")
            print(f"[5] Devanagari:  {translated['devanagari']}")

        return {
            "original_english":       text,
            "intermediate_bracketed": guarded,
            "hinglish_roman":         translated["roman"],
            "hinglish_devanagari":    translated["devanagari"],
            "metadata": {
                "domain":          self.config.domain,
                "target_language": self.config.target_language,
                "llm_model":       self.translator.chat.model if self.translator else None,
                "terms_extracted": len(terms),
                "technical_terms": [t[0] for t in terms],
            },
        }

    def translate_batch(self, texts: List[str], verbose: bool = False) -> List[Dict]:
        """Translate a list of sentences."""
        results = []
        for i, text in enumerate(texts):
            if verbose:
                print(f"\n=== [{i+1}/{len(texts)}] ===")
            results.append(self.translate(text, verbose=verbose))
        return results
