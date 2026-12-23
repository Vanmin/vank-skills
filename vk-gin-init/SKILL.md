---
name: vk-gin-init
description: Quickly generate a Go/Gin project skeleton with one GET /api/v1/greet example and user-selected storage templates. Use when initializing a new Gin backend.
---

# Initialize a Gin service

Load [the shared contract](../shared/vk-core-contract.md). Keep scaffolding
lightweight. Use the shared result contract with a short summary card and
skip routine execution records. For accidentally staged local records use
`git restore --staged -- vk/`.

Resolve the target directory and Go module path from the request or target
repository. Use the user's explicit storage selection, including none. If
unspecified, ask which of MongoDB, Postgres, and Redis to include. Allow
multiple choices or none and wait for the answer before generating files.

Invoke [the scaffold script](scripts/scaffold.py) using its absolute path.
Pass the resolved target directory, module path, and confirmed storage options.

```bash
python3 "$VANK_HOME/vk-gin-init/scripts/scaffold.py" "$TARGET_DIR" --module "$MODULE" --storage none
```

For storage, use `--storage mongo`, `--storage postgres`, `--storage redis`, or
combine selections as in `--storage mongo redis`. Each option adds only its
directory and example configuration. Postgres also adds a migrations directory.
The scaffold does not connect to storage or load the example YAML at runtime.
Use `--dry-run` for a requested preview or to inspect an existing target.
It checks conflicts and lists additions without writing or downloading.
Stop after the preview when that is all the user requested.
If the script reports a conflicting file, keep the existing file and resolve
the destination with the user.

The scaffold has one example route, `GET /api/v1/greet`, with a matching HTTP
request file. After the files are written, the scaffold script runs
`go mod download` in the target module. Finish after checking the file output
and the download result. If the download fails, report the error and leave the
generated files in place. Retry only `go mod download` in the generated
module once the cause is resolved. Skip builds, tests, service startup, and
database checks.

Report the target path, demo route, and selected storage templates. The
[original Gin architecture template](references/gin_service_template.md) is
available as a reference for later development.
