# Debating Researcher
### LightRAG + Cerebras (OpenAI) + LangGraph + Streamlit

---

## Overview

Debating Researcher builds a knowledge graph from your documents and then
answers questions using an internal four‑agent debate. When you ask a question,
the system runs through:

```
Your Question
     ↓
📚 LightRAG        – retrieves globally‑aware context from the KG
     ↓
📝 Proposer        – evidence‑based answer builder
     ↓
🔬 Critic          – finds flaws, gaps and weak assumptions
     ↓
🔄 Contradictor    – proposes the strongest counter‑interpretation
     ↓
⚖️  Evaluator      – synthesizes a calibrated final answer
     ↓
You get the response
```

The Streamlit UI shows each stage (toggleable) along with a final verdict.

---

## Setup

1. **Install dependencies**

```bash
python -m pip install -r requirements.txt
```

2. **Configure your API key**

The code uses the Cerebras/OpenAI client (via `openai`) with the
`gpt-oss-120b` model by default. Create a `.env` file in the project root and
add:

```
CEREBRAS_API_KEY=your_api_key_here
```

You can also export the variable in your shell before starting the app.

3. **Add your documents**

Place plain-text `.txt` or `.pdf` files into the `documents/` directory.  PDFs
are converted automatically using PyPDF2.

4. **Run the app**

```bash
streamlit run app.py
```

The first time you build the knowledge graph the app ingests all documents
and stores data under `rag_storage/`. Re-run the build step whenever you
add or modify files.

---

## Using the interface

- Upload files using the sidebar and click **Build Knowledge Graph**.
- Enter a question in the input box and press ▶︎ **Run**.
- Toggle **Show full debate** in the sidebar to view all four agent outputs.
- Query history appears at the bottom; click an entry to expand past debates.
- Re-ingest by uploading new content and rebuilding the graph.

---

## Embeddings

The default embedding model is `sentence-transformers/all-MiniLM-L6-v2` (384‑d,
local). To switch, adjust `simple_embedding_func` in `rag.py` and update
`embedding_dim` (e.g. 768 for `nomic-embed-text` via Ollama).

---

## Tips

- Clean, well‑formatted text gives the best results.
- Larger corpora produce richer graphs; ingestion may take several minutes.
- The final answer card is always shown; enable the debate view to inspect
  intermediate reasoning.
- You can rebuild the graph anytime after adding documents.

---

## Development

Core logic lives in:

- `rag.py` – LightRAG setup and retrieval helpers
- `agents.py` – system prompts and agent runners
- `graph.py` – LangGraph pipeline orchestrating the debate
- `app.py` – Streamlit front end

Feel free to tweak prompts, models, or retrieval parameters to suit your needs.
