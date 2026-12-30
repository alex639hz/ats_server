# ATS Station API

HTTP API of the station runtime, started by `src/main.py`.

- **Base URL:** `http://127.0.0.1:8088` (local machine only)
- **Authentication:** none
- **Format:** JSON request and response bodies
- **Interactive docs:** `/docs` (Swagger UI), `/redoc`, `/openapi.json`

## Errors

Errors return the matching HTTP status and a body of the form:

```json
{ "detail": "procedure 'validator' not found" }
```

A missing or wrongly typed parameter or body returns `422`, with a list of problems in `detail`.

## Station config

### `GET /station/instruments`

Returns the content of `configs/instruments.json`. The file is read on every request.

| Status | Meaning |
|---|---|
| 200 | File content |
| 404 | `instruments.json` not found |
| 500 | File not readable or not valid JSON |

### `POST /station/load_tests`

Replaces `configs/session.json` with the posted array of test objects. The write is atomic.

The `test` value of each object is the module name of a tester in `src/procs/testers/`.
It is **not verified** at this time (verification is switched off in the code), so a bad name
is reported only by `start-validate`.

```bash
curl -X POST http://127.0.0.1:8088/station/load_tests \
  -H "Content-Type: application/json" \
  -d '[{"test": "usb_test_example_proc", "test_name": "USB example", "port": null}]'
```

Response:

```json
{ "saved": 1, "path": "C:\\...\\configs\\session.json" }
```

| Status | Meaning |
|---|---|
| 200 | Saved |
| 422 | Body is not an array of objects |
| 500 | `session.json` not written |

## Station control

### `GET /station/on`

Powers on all power supplies of the station.

The response on success is the fixed string `"Utils.read_json(DEF_PATH_CONF_INSTRUMENTS)"`.
Use the status code, not the body.

| Status | Meaning |
|---|---|
| 200 | Powered on |
| 500 | Power on failed (including: station not loaded yet) |

### `POST /station/start-validate`

Builds the `validator` procedure from the tests listed in `configs/session.json`, in order,
and starts it. No request body. If any test fails to load, nothing is started.

Response: `"OK"`. It means the procedure was queued, not that the tests passed.
Follow progress with `GET /station/procedures/validator`.

| Status | Meaning |
|---|---|
| 200 | Queued |
| 400 | `session.json` has no tests, or a `test` value is not a valid module name |
| 404 | `session.json` or a listed test not found |
| 409 | The validator is already running |
| 500 | `session.json` not readable, or a test failed to load |

A validator that was stopped or has completed is replaced by the next call.

### `POST /station/stop/{label}`

Stops (halts) the procedure with this label.

```json
{ "label": "validator", "request": "stop" }
```

| Status | Meaning |
|---|---|
| 200 | Stop requested |
| 404 | No procedure with this label |

## Station monitor

All read-only.

### `GET /station/validator`

`true` if the validator procedure exists and is not halted, otherwise `false`.

### `GET /station/procedures`

The run state of every procedure:

```json
[
  {
    "label": "validator",
    "is_running": true,
    "is_halted": false,
    "active_step": "label of the current step"
  }
]
```

`active_step` is `null` when there is no active step. `is_running` is `false` while a
procedure sleeps between steps; `is_halted` is `true` only after it was stopped.

### `GET /station/procedures/{label}`

The run state of one procedure, as above. `404` if not found.

### `GET /station/procedures/{label}/context`

The context (run-time data) of one procedure. `404` if not found.

### `GET /station/context`

The framework context, including `station_config` once boot has loaded it.

In both context responses, values that JSON cannot encode are returned as strings.

## Framework routes

Provided by `ats_engine` on the same server.

| Method and path | Description |
|---|---|
| `POST /start/{proc_name}` | Start a procedure, or resume a stopped one. `404` if not found. |
| `POST /stop/{proc_name}` | Stop a procedure. Same effect as `/station/stop/{label}`. `404` if not found. |
| `GET /exit` | **Shuts down the framework.** |
| `POST /register?server_id=...` | Set `server_id` in the framework context. |
| `GET /config?server_id=...` | Unfinished: does the same as `/register`, and changes the context despite being a `GET`. |
| `GET /proc/{id}` | Unfinished: procedure by zero-based index. `400` if the index is invalid. The returned object may fail to encode. |
| `GET /test` | Writes the active threads to the log. |
| `GET /hello`, `POST /hello` | Connectivity check. |

## Users

Stored in the MongoDB `user` collection. A user is identified by email (case-insensitive).
Enabled by `ENGINE_FLAGS["enable_api_user"]`.

User fields: `email` (required on create), `name`, `role`. Responses also carry
`created_at` and `updated_at`.

| Method and path | Description | Success | Errors |
|---|---|---|---|
| `POST /users` | Create a user | 201, the user | 409 already exists |
| `GET /users?skip=0&limit=100` | List users (`limit` 1 to 1000) | 200, array | |
| `GET /users/{email}` | Get one user | 200, the user | 404 |
| `PUT /users/{email}` | Change only the fields sent | 200, the user | 400 no fields, 404, 409 email in use |
| `DELETE /users/{email}` | Delete a user | 200, `{"status": "OK", "email": "..."}` | 404 |

All user routes return `503` on a database error.
