
# Day18 FS10 - Deployment and Troubleshooting Runbook
## 1. Application Overview

The application uses Docker Compose with three services:

- API: FastAPI
- Database: PostgreSQL
- Web: Nginx reverse proxy

Application URL: http://localhost:8080

## 2. Starting the Application

Open PowerShell in the project directory.

Ensure the local `.env` file contains the required POSTGRES_PASSWORD variable.

Run:

```powershell
docker compose up -d --build
```

Check the containers:

```powershell
docker compose ps
```

## 3. Health Checks

Check application health:

```powershell
Invoke-RestMethod http://localhost:8080/health
```

Check database connectivity:

```powershell
Invoke-RestMethod http://localhost:8080/db-health
```

Check the simulated LLM endpoint:

```powershell
Invoke-RestMethod http://localhost:8080/demo-llm
```

## 4. Viewing Application Logs

View API logs:

```powershell
docker compose logs api
```

View recent logs:

```powershell
docker compose logs --since=10m api
```

Search for errors:

```powershell
docker compose logs api | Select-String "ERROR"
```

Inspect latency and OpenTelemetry metrics:

```powershell
docker compose logs api | Select-String "api.response.duration|api.requests.total|llm.operations.total|http.server.duration"
```

## 5. Restarting Services

Restart all services:

```powershell
docker compose restart
```

Rebuild and restart:

```powershell
docker compose up -d --build
```

Restart only the API:

```powershell
docker compose restart api
```

## 6. Stopping the Application

Stop the containers:

```powershell
docker compose down
```

The named PostgreSQL volume is retained when using this command.

Do not use `docker compose down -v` unless database volume deletion is intentionally required.

## 7. Troubleshooting

- If the API is unavailable, check `docker compose ps` and API logs.
- If the database is unhealthy, inspect database logs and verify the database environment configuration.
- If port 8080 is occupied, identify the process using that port before changing the Compose port mapping.
- If the application fails after a code change, rebuild using `docker compose up -d --build`.

## 8. Security

- Keep `.env` out of Git.
- Keep `.env` and `.env.*` excluded from Docker build contexts.
- Never commit passwords or API keys.
- Use GitHub Secrets or a managed secret store for deployment credentials.

## 9. Observability

OpenTelemetry collects application traces and metrics.

The local console exporter makes telemetry available through Docker logs.

Monitored information includes:

- API request counts
- API response duration
- HTTP server duration
- Database connection metrics
- Simulated LLM operation count
- Simulated LLM latency and token usage

The LLM endpoint is simulated. Real provider usage and daily API cost are not measured in this implementation.
