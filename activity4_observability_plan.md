
# Activity 4 – Observability Plan

## Objective
Identify traces, metrics and structured logs for the Day18 FS10 FastAPI application.

## 1. Trace Design

1. API Request Span – Records endpoint, request ID, status and duration.
2. Database Span – Records PostgreSQL operation duration and result.
3. LLM Span – Records model name, LLM latency, input tokens and output tokens.
4. API Response – Records the overall request completion.

## 2. Metrics

- API request count
- API response latency
- HTTP error count
- Database operation latency
- LLM request latency
- LLM input token count
- LLM output token count

## 3. Structured Logs

Logs should include:
- Timestamp
- Log level
- Service name
- Request ID
- Endpoint
- HTTP status code
- Operation result
- Error details when applicable

## 4. OpenTelemetry

OpenTelemetry will be used to instrument the application and collect traces, metrics and logs. Telemetry data can then be exported to a compatible observability backend.

## 5. Expected Outcome

The application should provide structured logs and a distributed trace showing the API request, database operation and LLM call, including LLM latency and token usage.
