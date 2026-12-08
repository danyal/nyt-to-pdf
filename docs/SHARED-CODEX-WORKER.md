# Shared Codex worker

One persistent `codex-worker` Docker container executes trusted personal jobs
serially. Its Node runner invokes the installed Codex CLI for each request;
there is no HTTP listener, Docker socket, API key or local model server.
The existing ChatGPT sign-in supplies subscription access. Idle polling calls
neither Codex nor OpenAI. Other projects use the same submission interface.

Bind persistent storage to `/data` and the private Codex state to
`/home/node/.codex`. Neither belongs in Git or the image:

```text
<worker-root>/
  state/                         # Private login/config and native Codex state
  projects/
    closer-look/
      pipeline/                  # Existing edition coordinator state/history
      jobs/<job-id>/
        request.json             # Atomic queue commit; version 1 request
        inputs/                  # Unmodified input snapshot
        outputs/
          files/                 # This run's working directory and file outputs
          result.json            # Structured final response, or result.txt
          generated/             # Native image outputs for this thread only
        logs/                    # Effective prompt, JSON events and stderr
        status.json
    another-project/jobs/...
```

`project` is a lowercase alphanumeric slug with optional hyphens, at most 80
characters. Jobs get unique IDs and fresh Codex conversations. Project names,
request/folder identity, relative image paths and file trees are validated;
symlinks and special files are rejected. Writes use the job workspace and Codex's
`workspace-write` sandbox; shell tools remain disabled as in the tested original
worker. These are trusted workflows sharing one container and login, not a
security boundary for mutually untrusted tenants. All projects use the same
account allowance. Native tool capabilities can differ from full desktop Codex.

The queue is files on disk, not an in-memory service. Input copying completes
before `request.json` is atomically committed. The runner picks queued jobs in
ID/time order and runs one at a time. Each request has a maximum 30-minute run
timeout; logs and results survive restart. Running jobs interrupted by a restart
are marked `interrupted` and are not automatically replayed. Committed queued
jobs remain queued and run after restart. Failed jobs need a new submission;
the calling workflow owns retry policy. A caller may create a `cancel` file in
the job directory to cancel queued/running work. No automatic data deletion is
configured.

Submit from a trusted host with Python 3.10+ and access to the bind mount:

```sh
python3 -m worker.shared_client \
  --root /persistent/codex-worker --project another-project \
  --inputs /private/input-folder --prompt-file /private/prompt.txt \
  --schema /private/response.schema.json --timeout 900
```

The command prints the persistent job path, waits and reports success/failure.
Use `--no-wait` to enqueue and return. `--image` accepts an input-relative image
path and may repeat; `--search` and `--art` enable the corresponding native
tools. Model and reasoning are configurable. Prompts should use relative paths;
legacy `/workspace/` references are translated to the actual job workspace and
the effective prompt is retained. `outputs/result.json` is the structured model
response; validation beyond the requested JSON schema belongs to the caller.
Do not submit a whole repository, credential directory or worker root as inputs.

## Installation and operations

Build from the narrow `worker/` context using a verified installed Codex base:

```sh
docker build --build-arg CODEX_BASE=<verified-installed-image> \
  --build-arg WORKER_REVISION=<reviewed-commit> \
  -t codex-worker:<reviewed-version> -f worker/Dockerfile worker/
python3 worker/install_shared_unraid.py \
  --root /persistent/codex-worker --state /persistent/codex-worker/state \
  --image codex-worker:<reviewed-version>
```

Use a local tag for the verified base image when building with BuildKit; a raw
`sha256:...` image ID in `FROM` is interpreted as a registry repository name.

The installer resolves the image to its installed SHA-256 ID, creates the
non-root read-only container with memory/CPU/log limits, saves the DockerMan
template, and adds autostart without removing other entries. It refuses to
replace an existing container. Upgrades require inspecting `docker diff`, backing
up configuration/template, comparing runner source, and retaining the old
container/image for rollback. Restarting the worker preserves stored files;
it does not resume an interrupted model call.

Check the container and its logs in Unraid's Docker tab. The health check reports
runner heartbeat only, not ChatGPT login validity, remaining allowance, job
success or edition readiness. Each job's `status.json` is authoritative for that
job. A Closer Look's HTTP `/status` remains authoritative for prepared editions.

A Closer Look still uses its existing 15-minute readiness schedule, Pacific
dates, reserve, bounded retries, evidence/rights reviews, image checks and atomic
publisher. Each AI stage submits a separate shared-worker job; validated final
responses and logs are returned to the edition coordinator. Codex does not see
the publication mount. The offline renderer remains a separate short-lived
container, while the Codex container stays running. Existing prepared editions
and daily feed URLs do not change.
