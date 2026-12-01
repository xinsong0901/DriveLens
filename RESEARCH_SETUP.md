# AI Model Research setup

Provider: OpenAI Responses API with hosted web search and structured output.
No new Python packages are needed. The default model is `gpt-5.5`;
override `OPENAI_RESEARCH_MODEL` with a model that supports web search and structured outputs.

Set `OPENAI_API_KEY` in the server environment, or create `.streamlit/secrets.toml`:

```toml
OPENAI_API_KEY = "your-api-key"
OPENAI_RESEARCH_MODEL = "gpt-5.5"
```

Do not put real credentials in this document or Git. `.streamlit/secrets.toml`
and `.env` are already ignored. Environment variables take precedence.
An `.env` file is not automatically loaded. Restart Streamlit after changing
its environment. API billing and model access must be enabled for the key.

Manual registration continues to work without credentials. A click on Research Model
sends only the submitted query and research instructions to OpenAI. Requests use
`store=false`, a 90-second network timeout and a 6,000 output-token limit. Web search
and model calls incur API charges; there are no automatic retries.

Research drafts retain per-field source IDs, with clickable public source links.
Only source URLs found in search results/opened pages or API citations are retained.
Primary-source classification and claim accuracy still require human review.
Unsupported fields show Unknown. AI-supplied benchmark information is discarded:
only the local verified CSV determines whether results already exist.

Review/edit the draft and confirm before clicking Add Draft to Model Library.
Registration uses the existing duplicate checks, exclusive lock and atomic replacement.
The resulting model remains Needs Evaluation, with benchmark=null. The draft and
source provenance are stored under `research_profile`; edited fields are marked and
are not attributed to the original source. The CSV is never written by this workflow.

Official references:
- https://developers.openai.com/api/docs/guides/tools-web-search
- https://developers.openai.com/api/docs/guides/structured-outputs
