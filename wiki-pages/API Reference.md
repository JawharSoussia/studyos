# API Reference

The FastAPI service defaults to `http://localhost:8000`. Interactive OpenAPI
documentation is available at `/docs` while the service is running.

## `GET /health`

Returns a liveness response:

```json
{
  "status": "ok",
  "service": "studyos"
}
```

## `POST /ask`

Answers a question using retrieved course material.

Request:

```json
{
  "question": "Que fait le pattern Factory Method ?",
  "provider": "ollama",
  "k": 4,
  "show_sources": true
}
```

Fields:

| Field | Type | Default | Constraints |
|---|---|---|---|
| `question` | string | required | 3 to 500 characters |
| `provider` | string | `ollama` | `ollama`, `groq`, `openai`, or `mistral` |
| `k` | integer | `4` | 1 to 10 retrieved chunks |
| `show_sources` | boolean | `true` | Include the deterministic source list |

Successful response:

```json
{
  "question": "Que fait le pattern Factory Method ?",
  "answer": "It delegates object creation to a factory method [S1].\n\nSources:\n[S1] Chapter.pdf, p.8",
  "provider": "ollama",
  "k": 4
}
```

## `POST /studyplan`

Generates a research summary, study plan, and quiz using the CrewAI workflow.

Request:

```json
{
  "topic": "Factory Method",
  "provider": "ollama"
}
```

Fields:

| Field | Type | Default | Constraints |
|---|---|---|---|
| `topic` | string | required | 3 to 200 characters |
| `provider` | string | `ollama` | `ollama`, `groq`, `openai`, or `mistral` |

Successful response contains `topic`, `provider`, `study_plan`, `quiz`, and
`research` fields. Generation can take several minutes with a local model.

## Validation and errors

Invalid request bodies return HTTP 422. Failures during model or retrieval
execution are returned as HTTP 500 with a `detail` field. Check the API
terminal logs and [[Troubleshooting]] for diagnosis.

## PowerShell examples

Check service health:

```powershell
Invoke-RestMethod http://localhost:8000/health
```

Ask a question:

```powershell
$body = @{
  question = "Que fait le pattern Factory Method ?"
  provider = "ollama"
  k = 4
  show_sources = $true
} | ConvertTo-Json

Invoke-RestMethod -Uri http://localhost:8000/ask -Method Post `
  -ContentType "application/json" -Body $body
```

Generate study material:

```powershell
$body = @{
  topic = "Factory Method"
  provider = "ollama"
} | ConvertTo-Json

Invoke-RestMethod -Uri http://localhost:8000/studyplan -Method Post `
  -ContentType "application/json" -Body $body
```
