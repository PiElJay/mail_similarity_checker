# Mail Similarity Checker

**Correlate phishing reports from `.eml` files.**

I built this prototype to explore a SOC triage problem. Several people can report versions of the same phishing email with different display names, subject references or HTML formatting. A similarity check can surface a report the team has already investigated so a SOAR workflow can link the new report to the same candidate campaign.

| When a file is submitted | What the API returns |
| --- | --- |
| No recent report meets the similarity threshold | `found_similar: false` and the ID of the saved report |
| A recent report meets the threshold | `found_similar: true`, the ID of the best match and its similarity percentage |

Every valid `.eml` is saved in Redis for 48 hours, including reports with a match. The SOAR workflow can use the match ID to look up an existing case. The score measures resemblance between reports. An analyst or the surrounding workflow decides whether they belong to the same campaign.

## Architecture

Docker Compose runs a Python API container built with FastAPI and a Redis container. Redis retains the original `.eml` alongside the fields and embedding used for comparison. Its data volume persists locally and its port stays inside the Compose network.

1. `POST /check-eml` accepts the raw bytes of an `.eml` file with content type `message/rfc822`. The API decodes the MIME message and extracts the sender, subject and main text or HTML body.
2. The API compares the new report with the retained reports. It combines string similarity for sender (20%) and subject (30%) with body similarity (50%). The body uses MiniLM embeddings and cosine similarity, with a text comparison fallback when the cosine score is below 0.70.
3. The API saves the new report and returns the highest score at or above 70%, if one exists. Re-uploading an identical file reuses its report ID and refreshes its retention window.

## Try it locally

Run from the repository root with Docker and the Compose plugin. The first build downloads the CPU dependencies and MiniLM model.

```bash
docker compose -f docker/docker-compose.yml up --build -d
curl --retry 20 --retry-all-errors --retry-delay 1 -fsS http://localhost:5000/health
```

Upload the two synthetic examples to a fresh instance. They represent two variations of the same delivery-themed report.

```bash
curl -fsS http://localhost:5000/check-eml \
  -H 'Content-Type: message/rfc822' \
  --data-binary @examples/delivery-1042.eml

curl -fsS http://localhost:5000/check-eml \
  -H 'Content-Type: message/rfc822' \
  --data-binary @examples/delivery-1043.eml
```

The first upload returns `found_similar: false`. The second returns `found_similar: true` with `email_id` for the previous report and `similarity_percent` for the score. Both responses include `report_id` for the uploaded file.

Open [the API docs](http://localhost:5000/docs) for the schemas. The original `POST /check-similarity` JSON endpoint remains available for workflows that already extract sender, subject and body.

Stop the demo with `docker compose -f docker/docker-compose.yml down`. Add `-v` if you also want to delete the demo's Redis volume.

## Prototype scope

This is a study for evaluating email correlation in a triage workflow. It scans the retained corpus on every request. In a real mail pipeline, tune the weights, threshold and retention window against labelled reports from that environment. Validate what goes into each comparison and where the surrounding workflow uses the result. The demo binds the API to localhost and has no built-in authentication. Use synthetic data for local evaluation.
