
import os

from opentelemetry import metrics, trace
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import (
    OTLPSpanExporter,
)
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.instrumentation.logging import LoggingInstrumentor
from opentelemetry.instrumentation.sqlalchemy import SQLAlchemyInstrumentor
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.sdk.metrics.export import (
    ConsoleMetricExporter,
    PeriodicExportingMetricReader,
)
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import (
    BatchSpanProcessor,
    ConsoleSpanExporter,
    SimpleSpanProcessor,
)

api_requests_counter = None
api_response_duration = None
llm_operations_counter = None


def setup_telemetry(app, engine=None):
    global api_requests_counter
    global api_response_duration
    global llm_operations_counter

    resource = Resource.create(
        {
            "service.name": "day18-fs10-api",
            "service.version": "1.0.0",
        }
    )

    # Configure distributed tracing
    provider = TracerProvider(resource=resource)

    endpoint = os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT")

    if endpoint:
        exporter = OTLPSpanExporter(endpoint=endpoint)
        provider.add_span_processor(BatchSpanProcessor(exporter))
    else:
        provider.add_span_processor(
            SimpleSpanProcessor(ConsoleSpanExporter())
        )

    trace.set_tracer_provider(provider)

    # Configure metrics
    metric_reader = PeriodicExportingMetricReader(
        ConsoleMetricExporter(),
        export_interval_millis=5000,
    )

    meter_provider = MeterProvider(
        resource=resource,
        metric_readers=[metric_reader],
    )

    metrics.set_meter_provider(meter_provider)

    meter = metrics.get_meter("day18-fs10-api")

    api_requests_counter = meter.create_counter(
        name="api.requests.total",
        description="Total number of API requests",
        unit="1",
    )

    api_response_duration = meter.create_histogram(
        name="api.response.duration",
        description="API response duration",
        unit="ms",
    )

    llm_operations_counter = meter.create_counter(
        name="llm.operations.total",
        description="Total number of simulated LLM operations",
        unit="1",
    )

    # Instrument application components
    FastAPIInstrumentor.instrument_app(app)
    LoggingInstrumentor().instrument(set_logging_format=True)

    if engine is not None:
        SQLAlchemyInstrumentor().instrument(engine=engine)

    return trace.get_tracer("day18-fs10-api")


def record_api_metrics(method, route, status_code, duration_ms):
    if api_requests_counter is not None:
        attributes = {
            "http.method": method,
            "http.route": route,
            "http.status_code": status_code,
        }

        api_requests_counter.add(1, attributes)
        api_response_duration.record(duration_ms, attributes)


def record_llm_metric():
    if llm_operations_counter is not None:
        llm_operations_counter.add(
            1,
            {"llm.provider": "simulation"},
        )
