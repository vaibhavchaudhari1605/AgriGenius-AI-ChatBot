# Agri Genius AI 🌾

A Python chatbot prototype for small-scale farmers. It retrieves source-attributed agricultural guidance, can optionally enrich a question with live weather, and uses **IBM watsonx.ai + Granite** to turn that evidence into a grounded answer.

It is deliberately usable without credentials: when Watsonx is not configured, the app runs an honest local-RAG demo rather than pretending to have live model access or current mandi rates.

## What is included

- Chat interface built with Streamlit
- Farm context: village/district, soil type, season, crop, and optional coordinates
- Source-visible RAG over a small, versioned advisory corpus
- Optional live-weather tool with timestamped Open-Meteo results
- Optional IBM watsonx.ai generator, defaulting to `ibm/granite-4-h-small`
- English and Hindi demo retrieval entries
- Safe crop-protection behavior: no made-up diagnosis or pesticide dose
- Unit tests for retrieval and fallback behavior

## Run it locally

Use PowerShell in this project folder:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
streamlit run app.py
```

Then open the local address printed by Streamlit (normally `http://localhost:8501`). The app works in offline demo mode immediately.

Run the regression checks with:

```powershell
python -m unittest discover -s tests -v
```

## Connect IBM watsonx.ai and Granite

1. Create or select a watsonx.ai project and create an IBM Cloud API key.
2. Copy `.env.example` to `.env`.
3. Set `WATSONX_APIKEY` and `WATSONX_PROJECT_ID` in `.env`.
4. Start the app again. Its model-status chip should change from **Offline RAG demo** to **watsonx.ai · ibm/granite-4-h-small**.

```dotenv
WATSONX_APIKEY=your_ibm_cloud_api_key
WATSONX_PROJECT_ID=your_watsonx_project_id
WATSONX_URL=https://us-south.ml.cloud.ibm.com
WATSONX_MODEL_ID=ibm/granite-4-h-small
```

The adapter uses the official `ibm-watsonx-ai` SDK's chat API through `ModelInference.chat()`. If your account or region exposes a different Granite model, set `WATSONX_MODEL_ID` to the model ID available in your project.

## Architecture

```text
Farmer chat + farm context
            |
      LocalRetriever
  (approved advisory corpus)
            |-------------------> optional live-weather tool
            |                              |
            +-------- retrieved facts -----+
                                           |
                           watsonx.ai Granite (optional)
                                           |
                         cited, cautious farm advice
```

Static advice and fresh data are intentionally separate. A demo or historic market record is never displayed as a current mandi price; connect an authorized eNAM/Agmarknet or state-market feed before relying on a sale decision.

## Where to add trusted data

The included corpus lives in [`data/knowledge_base.json`](data/knowledge_base.json). Each item has a title, source, URL, region, crop, update date, tags, and advisory text. For a real deployment:

1. Ingest and review material from ICAR, Krishi Vigyan Kendras, state agricultural departments, and approved product labels.
2. Chunk documents and preserve authority, state, district, crop, season, validity date, and URL on every chunk.
3. Replace the lightweight lexical retriever with `ibm/granite-embedding-278m-multilingual` plus Milvus, Chroma, or Elasticsearch.
4. Pull weather/alerts from an authorized IMD feed and market prices from an authorized eNAM/Agmarknet source.
5. Require a human-reviewed evaluation set before advising farmers at scale.

## Language and safety notes

The bundled Hindi records demonstrate multilingual retrieval. Do **not** claim that Granite alone reliably supports every Indian language: validate every target language, or add a tested translation/transliteration layer (for example, Bhashini or IndicTrans2) before retrieval and after response generation. Keep figures, units, crop names, location names, and source citations unchanged through translation.

Agriculture recommendations can affect income and safety. This prototype asks for evidence, uses a cautious fallback when evidence is weak, and avoids chemical doses. Farmers should confirm local weather alerts, market prices, diagnosis, and regulated product choices with authorized local sources.

## Helpful IBM references

- [Choose a watsonx.ai foundation model](https://www.ibm.com/docs/en/watsonx/saas?topic=models-choosing-model)
- [watsonx.ai RAG pattern](https://www.ibm.com/docs/en/watsonx/saas?topic=solutions-retrieval-augmented-generation)
- [Foundation-model inference with the Python SDK](https://www.ibm.com/docs/en/watsonx/saas?topic=library-inferencing-foundation-model)
