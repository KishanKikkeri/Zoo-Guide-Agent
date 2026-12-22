# Zoo Guide Agent

A bilingual visitor guide with a browser UI, a FastAPI lookup service, optional Wikipedia summaries and a two-stage Google ADK researcher and formatter. The local guide runs offline in English and Hindi.

**Demo Wildlife Park is fictional.** Its six species, three exhibit zones and local feeding schedule demonstrate the interface. These times are not visitor information for a real zoo. Replace zoo_guide/catalog.json with reviewed bilingual records before using it on site. Leave an unavailable time null. Wikipedia is used only for species background.

## Start locally

From the repository root with Python 3.12 in a POSIX shell

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -v
python main.py
```

Open http://localhost:8080 or /docs. GET /health checks the process. Try these in another terminal

```sh
curl -sS localhost:8080/query -H 'Content-Type: application/json' -d '{"query":"When do lions eat?"}'
curl -sS localhost:8080/query -H 'Content-Type: application/json' -d '{"query":"हाथी कहाँ है?","language":"hi"}'
curl -sS localhost:8080/query -H 'Content-Type: application/json' -d '{"query":"red panda","research":true}'
```

Use auto, en or hi for language. The local lookup matches catalog names and exhibit aliases. Try “all”, “Reptile House” or “tiger”. Unknown animals return found=false and the available names. Unpublished times stay unknown. The default mode shows facts and reference links without contacting Wikipedia. For one recognized species, research=true requests an English summary using only a fixed catalog page. Attribution links accompany results. If the request fails the local card still works. Request logs report match status and reference counts without user prompts.

## Optional Google ADK

Install requirements-adk.txt and export the values in .env.example for your own Vertex AI project. Use Application Default Credentials with model access. Start `adk web .` and select zoo_guide. The researcher uses lookup_zoo for park records and research_species for biology. The formatter uses the research output. Model calls can incur charges and send prompts to the configured provider. Use the deterministic API for exact schedule lookups.

## Container and Cloud Run

```sh
docker build -t zoo-guide .
docker run --rm -p 127.0.0.1:8080:8080 zoo-guide
gcloud run deploy zoo-guide --source . --region asia-south1 --no-allow-unauthenticated
```

Use a billing-enabled project, authenticated proxy and least-privilege service identity. Cloud Run collects stdout and stderr logs. Keep private by default. Never commit .env or credential files. The base container runs the lookup API without cloud credentials. After deployment verify the health route, a Hindi query and a missing feeding time. The original screenshots and recording in Docs show the earlier prototype.
