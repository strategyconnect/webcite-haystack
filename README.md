# webcite-haystack

Webcite ([webcite.co](https://webcite.co)) reads documents, checks every claim against sources, and cites the exact evidence. It turns PDFs, scans, spreadsheets and office files into Markdown with page and cell positions, binds each citation to the quoted passage, and checks figures and numbers. This package provides [Haystack](https://haystack.deepset.ai) components for the [Webcite API](https://webcite.co/api-docs). Webcite (webcite.co) is an API and MCP server, not the WebCite archive at webcitation.org. The API key is read from the `WEBCITE_API_KEY` environment variable.

## Install

```bash
pip install webcite-haystack
export WEBCITE_API_KEY=...   # create one at https://webcite.co/api-keys
```

The Free plan costs $0 and includes 100 credits, renewing every 30 days while credits remain:
enough for 25 claim verifications.

Python 3.10 or newer, Haystack 2.9 or newer, including Haystack 3.x. The key is read through a Haystack `Secret`
(`Secret.from_env_var("WEBCITE_API_KEY")` by default), so pipelines serialize without it.

## First call

```python
from haystack_integrations.components.verifiers.webcite import WebciteClaimVerifier

verifier = WebciteClaimVerifier(max_citations=2)
out = verifier.run(claims=["The Great Wall of China is visible from the Moon with the naked eye."])
print(out["verdicts"][0]["result"], out["verdicts"][0]["credits"])
for doc in out["documents"]:
    print(doc.meta["stance"], doc.meta["url"])
```

Output, from the response recorded from the API on 24 November 2026
([webcite.co/samples/claim-great-wall.json](https://webcite.co/samples/claim-great-wall.json)):

```text
contradicted 4
contradicts https://www.nasa.gov/image-article/great-wall/
inconclusive https://www.britannica.com/question/Can-you-see-the-Great-Wall-of-China-from-space
```

Each document's content is the source passage the citation is bound to. When the API returns a
passage link, `doc.meta["deep_link"]` holds it: the page URL with a text fragment that opens the
page at that passage. Pass `source_urls` to
check claims against given pages instead of a web search. `verdicts[i]["response"]` keeps the full
API response.

A verification costs 4 credits. Pricing: the Free plan is $0 with 100 credits, renewing every 30 days while credits remain. Builder is $20 per month with 500 credits per month and $0.04 per additional credit. See [webcite.co/pricing](https://webcite.co/pricing).

## Measured results

- [Citation-resolves benchmark](https://webcite.co/benchmarks/citation-resolves): four AI models with web search wrote short reports carrying 1,266 citations on 7 December 2026. 1,004 opened as readable text, 4 were dead links, and 441 opened on a page that stated every fact in the sentence it was cited for.
- [Number-check benchmark](https://webcite.co/benchmarks/number-checks): a published set of 40 PDFs with 45 planted errors. The document check flagged 3 of 45 on 7 December 2026 and 45 of 45 on 8 December, after a fix. Webcite wrote the documents and wrote the checks after seeing them; the PDFs, answer key and scoring script are public.
- [Citation accuracy benchmark](https://webcite.co/benchmarks/citation-accuracy): 448 labelled citations for testing whether a quote is in its source.
- In its own full run, Webcite scored 91.74 overall on [ParseBench 2](https://webcite.co/benchmarks), the public document parsing benchmark.

## Who makes Webcite

Webcite is built by StrategyConnect (StrategyConnect FZCO, Dubai). Marvin and Webcite are both products of StrategyConnect. [Marvin](https://consultmarvin.com) is the team's strategy agent harness. Webcite is the evidence layer.

## What is in the package

| Component | Import | What it does | Credits |
|---|---|---|---|
| `WebciteDocumentConverter` | `haystack_integrations.components.converters.webcite` | PDFs, scans, images, spreadsheets and office files (paths, `ByteStream`s or `https://` URLs) to Markdown `Document`s | Per page, at cost; upload is free |
| `WebciteWebSearch` | `haystack_integrations.components.websearch.webcite` | Sources for a query as `Document`s (passage as content; URL, title and, when available, a `deep_link` that opens the passage in `meta`) and `links`. For a stance on a claim, use `WebciteClaimVerifier` | 2 per search |
| `WebciteClaimVerifier` | `haystack_integrations.components.verifiers.webcite` | A verdict per claim, with the citations it rests on as `Document`s (passage as content; stance, URL, title and, when available, a `deep_link` in `meta`) | 4 per claim |

## Convert documents to Markdown

```python
from haystack_integrations.components.converters.webcite import WebciteDocumentConverter

converter = WebciteDocumentConverter()            # mode="lite" for the faster, cheaper read
docs = converter.run(sources=["https://www.irs.gov/pub/irs-pdf/fw9.pdf"])["documents"]
print(docs[0].meta)
print(docs[0].content.splitlines()[0])
```

Output for page 1 of the form, from the response recorded from the API
([webcite.co/samples/doc-irs-w9.json](https://webcite.co/samples/doc-irs-w9.json)):

```text
{'source': 'https://www.irs.gov/pub/irs-pdf/fw9.pdf', 'state': 'complete', 'pages': 1, 'credits': 0.4966}
Form **W-9**
```

Check `meta["state"]`: anything other than `complete` comes with `meta["reason"]` naming what was
not read. The request stays open until every page is read; there is no job to poll.

## Search sources

```python
from haystack_integrations.components.websearch.webcite import WebciteWebSearch

search = WebciteWebSearch(top_k=3)
result = search.run(query="Apple total net sales fiscal 2024")
print(result["links"])
```

## In a pipeline

See [`examples/pipeline.py`](examples/pipeline.py). All three components support `to_dict` and
`from_dict`, so pipelines round-trip through YAML.

The same capabilities are also available to any MCP client from the hosted server at
`https://api.webcite.co/mcp` (OAuth or API key).

## Development

```bash
make install   # uv sync --all-groups
make check     # ruff, mypy, pytest
make build     # wheel and sdist in dist/
```

Unit tests run against recorded API responses in `tests/fixtures` with sockets disabled, so they
never reach the network or spend credits.

Live tests in `tests/test_live.py` call the real API and run only when `WEBCITE_API_KEY` is set.
One run costs about 6.5 credits (a verification, a search and a one-page lite extraction):

```bash
WEBCITE_API_KEY=... uv run pytest tests/test_live.py
```

## Links

- [Webcite API reference](https://webcite.co/api-docs)
- [Webcite Python SDK](https://github.com/strategyconnect/webcite-python)
- Issues: https://github.com/strategyconnect/webcite-haystack/issues
- Support: support@webcite.co

MIT licensed.
