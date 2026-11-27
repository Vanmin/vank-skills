---
name: vk-gin-init
description: Quickly generate a Go/Gin project skeleton with one GET /api/v1/greet example and user-selected storage templates. Use when initializing a new Gin backend.
---

# Initialize a Gin service

Resolve the target directory and Go module path from the request or target
repository. Before generating files, confirm the storage selection. If the
user has not specified one, ask which of MongoDB, Postgres, and Redis to
include, allowing multiple choices or none. Wait for their answer before
generating anything.

Invoke [the scaffold script](scripts/scaffold.py) using its absolute path.
Pass the resolved target directory, module path, and confirmed storage options.

```bash
python3 /path/to/vk-gin-init/scripts/scaffold.py /path/to/my-service --module example.com/my-service --storage none
```

For storage, use `--storage mongo`, `--storage postgres`, `--storage redis`, or
combine selections as in `--storage mongo redis`. Each option adds only its
directory and example configuration. Postgres also adds a migrations directory.
If the script reports a conflicting file, keep the existing file and resolve
the destination with the user.

The scaffold has one example route, `GET /api/v1/greet`, with a matching HTTP
request file. After the files are written, the scaffold script runs
`go mod download` in the target module. Finish after checking the file output
and the download result. If the download fails, report the error and leave the
generated files in place. Skip builds, tests, service startup, and database checks.

Report the target path, demo route, and selected storage templates. The
[original Gin architecture template](references/gin_service_template.md) is
available as a reference for later development.
