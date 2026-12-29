# ServiceFlow ticket triage

A technician can review, edit and hold a suggested response to a fictional meeting-room issue. This local, AI-assisted prototype compares the incoming text to three fictional runbooks with TF-IDF and cosine similarity. A small set of rules routes the request to a draft, a clarification or escalation. Every outcome requires review.

## Run locally

Tested on Python 3.12.16 with the standard library only. From this directory run

```sh
python3 -m unittest -v
python3 evaluate.py
python3 app.py
```

Open http://127.0.0.1:8765 and select **Room display says no signal**, then **Draft next step**. The expected route is `draft` with source `SF-DISPLAY-01`. Try **Room has no audio** for a clarification. Hold the response to see it in the local review history. Reload to clear the log. Stop the server with Ctrl+C.

## Evidence and limits

The eight regression tests passed. One of them checks the same 12 developer-written synthetic examples as the evaluation script. All 12 matched both their expected route and source and required review. A separate launch of the application returned HTTP 200 on the home page and the expected display draft from POST /triage.

The examples overlap with the runbook wording. The similarity score is a ranking signal. Real-world accuracy and safety remain unmeasured. Keyword checks can miss sensitive or ambiguous requests. Use fictional inputs only. No tickets are sent to an external system and no commands or generative model calls run. There is no persistent ticket store, access control, dashboard integration or production deployment.

## Files

- `serviceflow.py` handles ranking and routing.
- `runbooks.json` and `evaluation.json` hold the fictional knowledge base and examples.
- `app.py` serves the review interface on loopback.
- `test_triage.py` checks normal responses, invalid inputs, routing and API behaviour.
