"""Live tests against the Webcite API. They run only when WEBCITE_API_KEY is set.

One run costs about 6.5 credits: verify 4, search 2, lite extraction of a one-page PDF 0.5.
"""

from __future__ import annotations

import os

import pytest

from haystack_integrations.components.converters.webcite import WebciteDocumentConverter
from haystack_integrations.components.verifiers.webcite import WebciteClaimVerifier
from haystack_integrations.components.websearch.webcite import WebciteWebSearch

pytestmark = [
    pytest.mark.enable_socket,
    pytest.mark.skipif(not os.environ.get("WEBCITE_API_KEY"), reason="WEBCITE_API_KEY not set"),
]

W9 = "https://www.irs.gov/pub/irs-pdf/fw9.pdf"
NASA = "https://www.nasa.gov/image-article/great-wall/"


def test_live_search_returns_linked_passages() -> None:
    result = WebciteWebSearch(top_k=2).run(query="Is the Great Wall of China visible from space?")
    assert 1 <= len(result["documents"]) <= 2
    assert all(link.startswith("http") for link in result["links"])
    assert all(doc.content for doc in result["documents"])


def test_live_verifier_contradicts_the_great_wall_claim() -> None:
    claim = "The Great Wall of China is visible from the Moon with the naked eye."
    out = WebciteClaimVerifier(max_citations=2).run(claims=[claim], source_urls=[NASA])
    verdict = out["verdicts"][0]
    assert verdict["result"] == "contradicted"
    assert out["documents"], "expected at least one cited passage"
    assert all(doc.meta["claim"] == claim and doc.content for doc in out["documents"])


def test_live_converter_reads_a_pdf_to_markdown() -> None:
    doc = WebciteDocumentConverter(mode="lite").run(sources=[W9])["documents"][0]
    assert doc.meta["state"] == "complete"
    assert "W-9" in doc.content
