---
name: vk-gin-init
description: Scaffold a runnable Go/Gin backend service from the Vank Gin template. Use for new Gin services or explicit requests to apply this template.
---

# Initialize a Gin service

Read the bundled [Gin service template](references/gin_service_template.md) for the
directory layout, dependency versions, startup and shutdown order, storage
clients, and HTTP contract. Use the target directory and Go module path from
the request or target repository. Inspect existing files before writing and
adapt to the target's layout and dependencies when it already has conventions.

1. Generate the runnable `cmd/server` entry point, `configs/config.example.yaml`,
   and the `internal` packages from the template. Wire Viper, Zap, MongoDB,
   Postgres, Redis, jobs, and Gin in the documented order. Keep the three
   stores enabled and checked at startup by default. Follow any storage scope
   the user specifies. Ignore `configs/config.yaml` and use placeholders for
   credentials in the example.
2. Register `/healthz` and `/readyz` and preserve the template's middleware
   order and `code/msg/data` response contract. Keep route registration in
   `handler`. Put requested resources under `/api/v1`, pass request contexts
   through `handler → service → model`, and add `.http` examples for the
   generated endpoints. Add migrations and indexes when the service defines
   persisted resources.
3. Make cleanup work on startup errors as well as on `SIGINT` and `SIGTERM`.
   Return errors from the function that owns deferred cleanup before exiting.
   Drain HTTP, stop and wait for any running jobs, then close initialized
   stores in reverse order. Bound store pings and HTTP shutdown with timeouts.
4. Format the Go files, resolve module dependencies with `go mod tidy`, and
   run `go test ./...` and `go build ./...`. Verify liveness and readiness,
   including the readiness failure response, and cover success and invalid
   input or missing data for generated business routes. When test stores are
   available, start the service with `-config`, check health and readiness over
   HTTP, and verify graceful shutdown. Report which runtime checks ran and
   which require test stores.

Summarize the generated scaffold, startup command, and verification results
using the [shared result contract](../shared/vk-core-contract.md#4-unified-result-contract).
