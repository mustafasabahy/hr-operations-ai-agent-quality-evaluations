# Remote agent evaluations

This DeepEval suite calls the deployed agent through LangGraph's `RemoteGraph`.
It does not import or invoke the local graph. All current scenarios are
read-only.

Configure `.env` with the deployment URL and credentials shown in
`.env.example`, then run:

```bash
RUN_DEEPEVAL_EVALS=1 uv run deepeval test run tests/evals
```

Without `RUN_DEEPEVAL_EVALS=1`, normal `pytest` runs skip these remote,
model-backed evaluations.

## Select what to run

Run a complete level by directory:

```bash
RUN_DEEPEVAL_EVALS=1 uv run deepeval test run tests/evals/basic
RUN_DEEPEVAL_EVALS=1 uv run deepeval test run tests/evals/medium
RUN_DEEPEVAL_EVALS=1 uv run deepeval test run tests/evals/hard
```

Run a level by marker while targeting the complete suite:

```bash
RUN_DEEPEVAL_EVALS=1 uv run deepeval test run tests/evals -m eval_basic
RUN_DEEPEVAL_EVALS=1 uv run deepeval test run tests/evals -m eval_medium
RUN_DEEPEVAL_EVALS=1 uv run deepeval test run tests/evals -m eval_hard
```

Run one exact scenario using its stable pytest node ID:

```bash
RUN_DEEPEVAL_EVALS=1 uv run deepeval test run \
  'tests/evals/basic/test_basic.py::test_basic_remote_tool_call[get-vacation-balance]'
```

Use `uv run pytest tests/evals --collect-only -q` to list all available node
IDs without calling the deployment.

## Levels

- `basic`: a single request with one expected tool and exact arguments.
- `medium`: multiple tools for one request, with exact tool and argument checks.
- `hard`: a stateful multi-turn goal using a temporary remote thread.
