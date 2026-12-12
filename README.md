# AirSense AI

An air-quality monitoring and PM2.5 forecasting prototype.

## Features
- For India, current conditions from the official CPCB CAAQMS monitoring network (no API key), with an hourly forecast and 30-day history from Open-Meteo/CAMS.
- Elsewhere, the Google Air Quality API (optional key) with a labelled Open-Meteo/CAMS fallback.
- A US EPA AQI headline and six pollutant concentrations.
- A Random Forest baseline estimating next-hour PM2.5 concentration.
- A full-screen assistant dashboard opened from the floating chat button.
- A cursor-following green gradient that respects reduced-motion settings.
- A free, rule-based Q&A assistant that works offline with no key.
- Optional free hosted models through OpenRouter, with streaming answers.
- An optional local model through Ollama on your Mac.

## Run locally
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
streamlit run app.py
```

## Live air-quality provider

AirSense needs **no API key** for its default live path.

**India — official CPCB stations (keyless).** AirSense reads the CPCB CAAQMS feed at <https://airquality.cpcb.gov.in/caaqms/iit_rss_feed_with_coordinates>. It finds the CPCB stations within 25 km of the selected place and blends their readings by inverse distance. CPCB publishes 0–500 **sub-indices**, not raw concentrations, so AirSense inverts them with CPCB's official breakpoints and then derives the headline US EPA AQI from station PM₂.₅. The interface names the nearest station, the number of stations used and their update time, and shows the CPCB station AQI for comparison. The hourly trend and forecast still come from Open-Meteo CAMS and are labelled as model estimates.

**Global — Google Air Quality (optional).** Set `GOOGLE_AQI_API_KEY` in `.env` locally or under Streamlit Cloud **App settings → Secrets** to enable Google for locations outside India:

```toml
GOOGLE_AQI_API_KEY = "your-key"
```

Enable billing and the **Air Quality API** in a Google Cloud project, then create an API key. Google currently provides 10,000 free calls per month for this SKU; AirSense caches each location for an hour to stay inside that cap. The request asks Google for the US EPA index (`usa_epa`) via `customLocalAqis`.

**Fallback.** If no CPCB station is nearby, no Google key is set, or Google is unreachable, AirSense falls back to **Open-Meteo CAMS** and labels that fallback clearly. It never presents a fallback as station or Google data. Model readings are estimates, not physical measurements.

## Assistant dashboard

Click the floating chat button in the bottom-right corner. The old small panel is now a full-screen, ChatGPT-style dashboard with a live reading badge, model picker, suggestion cards, a chat thread and a composer. **New chat** resets the thread; **✕** returns to the page. The green gradient behind the dashboard follows the pointer and is disabled when `prefers-reduced-motion` is set.

The dashboard defaults to the **AirSense rules** model: curated, context-grounded answers that work with no key, no account and no network call. Answers use the current city, the live reading, the 48-hour forecast, the 30-day history, the city-vs-rural gap and the personal advisory.

Free hosted models use OpenRouter's OpenAI-compatible API. Create a free key at <https://openrouter.ai/keys>, expand **Use a free hosted model**, and paste it in. The key is kept in Streamlit session state only — it is never written to disk. You can also set `OPENROUTER_API_KEY` in `.env` or Streamlit secrets so a key is available before the page loads. The model menu fetches the current zero-price catalogue from OpenRouter, with a small fallback list if the catalogue is unreachable. Answers stream token by token; if the provider rejects the key or rate-limits a model, the dashboard explains why and falls back to the offline rules.

## Local model with Ollama
Install Ollama from https://ollama.com/download, then run:
```bash
ollama pull gemma3:1b
ollama serve
```
If Ollama is already running as a Mac app, you do not need to run `ollama serve` again. Select **Ollama · on this Mac** in the assistant's model menu. This mode only works when the app can reach Ollama on the same machine. It will not work on Streamlit Community Cloud because the cloud server cannot access your Mac's localhost.

## Public deployment
Deploy the repository on Streamlit Community Cloud with `app.py` as the main file. No air-quality key is required: Indian locations use the CPCB CAAQMS feed and other locations use the labelled Open-Meteo/CAMS fallback. Add `GOOGLE_AQI_API_KEY` under App settings → Secrets if you also want Google Air Quality outside India. The **AirSense rules** assistant works without an AI key. To offer free hosted models, add `OPENROUTER_API_KEY`; otherwise visitors can paste their own free key into the dashboard for the session. The local Ollama option is intended for local use only.

## Data and scientific limitations
- CPCB station readings are official monitoring data; the headline US EPA AQI is a deterministic derivation from station PM₂.₅, not CPCB's own National AQI.
- Google Air Quality and Open-Meteo CAMS are provider model estimates/forecasts, not necessarily measurements from a nearby physical monitoring station.
- The US EPA AQI headline comes from the active provider. When a provider cannot supply a US index, AirSense derives an indicative value from PM₂.₅ and labels it as derived.
- US AQI and European AQI are different scales and are not India's CPCB AQI. AirSense keeps the headline on the US EPA scale.
- The ML target is next-hour PM2.5 concentration, not official CPCB AQI.
- The Random Forest is a baseline. Report the held-out MAE honestly; do not describe it as guaranteed forecasting accuracy.
- The scientific assistant defaults to curated responses and keyword matching. Optional hosted or local models generate their own answers from the same page context, so treat those answers as model output, not a verified source.


## Chemistry lab and hosted AI

The Chemistry Lab uses a dimensionless educational ozone-response surface. Its controls are not measured concentrations and its index is not ozone concentration, AQI, or a validated chemical-kinetics result.

The assistant dashboard defaults to the offline rule-based knowledge base. Optional free hosted models are called through OpenRouter's OpenAI-compatible chat-completions endpoint; paste a free key into the dashboard or add `OPENROUTER_API_KEY` to `.env` / Streamlit secrets. A legacy `OPENAI_API_KEY` / `OPENAI_BASE_URL` / `OPENAI_MODEL` path remains in `src/chat.py` for other compatible endpoints but is not exposed in the dashboard. Never commit API keys. API access, billing and age eligibility are governed by the provider; a parent/guardian may need to set up and manage access.

The PM2.5 Random Forest remains a baseline next-hour concentration estimate, not an official AQI forecast.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python3 -m streamlit run app.py
```


## Location search

The app searches place names through the Open-Meteo Geocoding API. Users select a matching city/place; coordinates and the country code are resolved internally and passed to the air-quality provider. For India, the country code selects the CPCB CAAQMS feed; otherwise Google (if configured) or Open-Meteo CAMS is used.

## AQI standards and data provenance

- For Indian locations the headline is derived from CPCB station sub-indices within 25 km. AirSense inverts the sub-indices to concentrations with CPCB's breakpoints, blends them, and converts the resulting PM₂.₅ to the US EPA scale. The interface names the nearest station, the station count, the update time and CPCB's own AQI.
- CPCB stations are official monitoring sites, but the US EPA conversion is AirSense's own derivation. It is not the CPCB National AQI, which uses a 24-hour average and a different scale.
- US AQI and European AQI are different index systems and are not interchangeable.
- Google and Open-Meteo/CAMS pollutant values are labelled model-based estimates, not nearby station measurements.
- The official OGD dataset is published by CPCB / Ministry of Environment, Forest and Climate Change: https://www.data.gov.in/catalog/real-time-air-quality-index
- CPCB monitoring network and methodology documents: https://app.cpcbccr.com/ccr_docs

No CPCB developer key is used. Never present a derivation as an official CPCB AQI.


## CPCB CAAQMS feed

For Indian cities, AirSense reads the official CPCB CAAQMS station feed at <https://airquality.cpcb.gov.in/caaqms/iit_rss_feed_with_coordinates>. The feed is public and needs no key or signup. The feed publishes 0–500 pollutant sub-indices, so AirSense inverts each one to a concentration with CPCB's official breakpoints, blends the nearby stations (within 25 km) by inverse distance, and derives the US EPA AQI from the blended PM₂.₅. The closest station is reported for provenance. If the feed fails or no station with PM₂.₅ is nearby, the page falls back to the labelled Open-Meteo CAMS headline.


## Local AI with Ollama

AirSense supports a local model through Ollama, so the Research Assistant does not require a hosted API key. Install Ollama from https://ollama.com and open it. In Terminal, download a model using Ollama's model picker or the command shown in its app/docs. Keep Ollama running, select **Local LLM · Ollama** in the AirSense sidebar, and enter the exact model tag installed on your Mac (the default UI value is `llama3.2:3b`). Local requests use `http://localhost:11434/api/chat`; no hosted key is used.

For Indian locations the headline uses the official CPCB CAAQMS station network, blended within 25 km and converted to the US EPA scale. It is a deterministic derivation from station PM₂.₅, not the CPCB National AQI or a citywide official index.
