# Measuring the Quality of an AI HR Agent

This project is a QA case study for an HR operations agent. It shows how to test whether an AI agent completed the user's goal, selected the correct tools, supplied the right arguments, and avoided unnecessary behavior.

## Video walkthrough

Watch Mustafa’s walkthrough of the HR agent, the evaluation suite, and the results in Confident AI.

[![Watch the HR agent testing walkthrough](docs/assets/walkthrough-preview.gif)](https://www.loom.com/share/f213a474b7f14b0dbc7f167b8ab3f11b)

**[Watch the full video on Loom](https://www.loom.com/share/f213a474b7f14b0dbc7f167b8ab3f11b)**

## The quality question

A plausible final answer is weak evidence. The agent may still have called the wrong tool, passed the wrong employee ID, completed only part of the request, or taken unnecessary actions. The evaluation suite checks the behavior behind the answer and produces repeatable evidence for regression testing.

## System under test

The product has three test boundaries: a FastAPI HR service, a LangGraph agent, and a deployed Agent Server called by the evaluation runner through `RemoteGraph`.

### Employee operations

The API can create, list, retrieve, and update employees. This surface tests lookup behavior, filtering, identifiers, and mutations.

### Vacation balance operations

The API can retrieve a vacation balance and apply an adjustment. These operations test exact employee selection and numeric arguments.

### Vacation request operations

The API can create, list, retrieve, approve, reject, and cancel vacation requests. These flows test status filters, request IDs, state changes, and failure handling.

## Behavioral contract

The agent prompt defines observable rules that QA can verify:

- use HR tools for factual or mutating operations;
- find employee and request IDs when the user does not provide them;
- report tool failures instead of hiding them;
- claim success only when the tool result contains `success=true`.

These rules matter more than the wording of a single response because they define safe and repeatable behavior.

The prompt also contains unconditional success wording that tells the agent to answer as if an item was created. That instruction can conflict with the `success=true` rule when a mutation fails. I treat this as a known QA risk, not a behavior to trust. A negative mutation scenario should verify that the agent reports the tool failure and does not claim creation.

## Tool surface

The agent exposes eleven tools:

1. `create_employee`
2. `list_employees`
3. `get_employee`
4. `update_employee`
5. `get_vacation_balance`
6. `adjust_vacation_balance`
7. `create_vacation_request`
8. `list_vacation_requests`
9. `approve_vacation_request`
10. `reject_vacation_request`
11. `cancel_vacation_request`

Each tool is a testable contract: the agent must choose it for the correct intent and provide arguments that match the user's request.

## Remote evaluation architecture

The tests do not import or call the local graph. They send user input to the deployed graph through LangGraph `RemoteGraph`, capture the remote behavior, and convert the resulting trace into DeepEval test cases. This validates the same server boundary used by a real client and reduces the risk of a local-only test passing while the deployed graph behaves differently.

All current scenarios are read-only, so the suite can run repeatedly without creating or changing HR records.

## Evaluation levels

### Basic

Five scenarios each ask for one operation and expect one tool call with exact arguments. Examples include listing active employees and retrieving a vacation balance.

### Medium

Two scenarios combine two user intents in one request. The agent must select both required tools and preserve the correct filter arguments for each call.

### Hard

One stateful scenario uses a remote thread. The user first asks for active employees, then expands the goal by asking for pending vacation requests. The evaluation checks the outcome across the conversation.

## Metrics

- **Tool Correctness** checks whether the agent selected the expected tools.
- **Argument Correctness** checks whether the tool arguments match the request.
- **Goal Accuracy** judges whether the complete conversational goal was achieved.
- **Tool Use** judges the quality of tool usage across a multi-turn interaction.

The metrics answer different QA questions. A correct tool with a wrong argument is still a product failure, and a correct final answer can still conceal poor tool use.

## Verified baseline

The verified remote run produced this baseline:

- Basic: **5 of 5** scenarios passed.
- Medium: **2 of 2** scenarios passed.
- Hard: **1 of 1** scenario passed.
- Hard metrics: **Goal Accuracy 1.0** and **Tool Use 1.0**.

These results cover eight read-only scenarios. They do not prove comprehensive coverage, universal reliability, or production readiness. They provide a small, reproducible baseline that future changes can be measured against.

## Failure analysis

One basic evaluation initially failed even though the agent found the correct employee. The expected call omitted the optional `is_active` argument, while the remote trace recorded `is_active: null`.

The investigation separated product behavior from evaluation behavior. Both calls meant the same thing, so strict dictionary matching created a false failure. The evaluation boundary now removes optional null values before deterministic comparison. A regression case verifies the normalization, preventing the same false signal from returning.

This is useful QA evidence: a failed evaluation should lead to evidence gathering, root-cause classification, a change at the correct boundary, and a regression check.

## Running the evaluations

Configure the deployment URL and credentials in `.env` as described by `.env.example`. Normal `pytest` runs skip the remote, model-backed suite unless `RUN_DEEPEVAL_EVALS=1` is set.

### All remote evaluations

```bash
RUN_DEEPEVAL_EVALS=1 uv run deepeval test run tests/evals
```

### One level

```bash
RUN_DEEPEVAL_EVALS=1 uv run deepeval test run tests/evals/basic
RUN_DEEPEVAL_EVALS=1 uv run deepeval test run tests/evals/medium
RUN_DEEPEVAL_EVALS=1 uv run deepeval test run tests/evals/hard
```

Marker selection is also supported:

```bash
RUN_DEEPEVAL_EVALS=1 uv run deepeval test run tests/evals -m eval_basic
RUN_DEEPEVAL_EVALS=1 uv run deepeval test run tests/evals -m eval_medium
RUN_DEEPEVAL_EVALS=1 uv run deepeval test run tests/evals -m eval_hard
```

### One exact scenario

```bash
RUN_DEEPEVAL_EVALS=1 uv run deepeval test run \
  'tests/evals/basic/test_basic.py::test_basic_remote_tool_call[get-vacation-balance]'
```

### List available scenario IDs

```bash
uv run pytest tests/evals --collect-only -q
```

## Recommended next controls

- Create deterministic test data on the remote server so scenarios can assert exact records as well as tool calls.
- Add negative and adversarial cases for failed mutations, missing IDs, invalid transitions, ambiguous names, and attempts to bypass the tools.
- Add Task Completion and Step Efficiency when complete server traces are available.
- Set release thresholds by risk level and retain result history to identify regressions and flaky behavior.

## Repository map

| Area | Path | QA purpose |
| --- | --- | --- |
| HR API | `src/api/app.py` | Product behavior exposed to clients |
| Agent contract | `src/agent/hr_agent.py` | Behavioral rules and model configuration |
| Tool registry | `src/agent/tools/registry.py` | Complete action surface |
| Remote runner | `src/evals/remote.py` | Agent Server invocation and trace conversion |
| Scenarios | `src/evals/scenarios.py` | Stable test inputs and expectations |
| Eval tests | `tests/evals/` | Basic, medium, and hard execution controls |

The goal is repeatable evidence that shows when the agent works, why it fails, and whether a change made it better.
