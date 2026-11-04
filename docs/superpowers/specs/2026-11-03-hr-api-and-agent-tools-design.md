# HR API and Agent Tools Design

## Purpose

Build a small, deterministic HR system for evaluating whether a LangChain agent can select tools, supply valid arguments, chain multiple operations, and respond correctly to business-rule failures. The first version prioritizes clarity and reliable tests over production-scale infrastructure.

## Scope

The system supports employee CRUD, vacation balance adjustments, and vacation request creation, listing, approval, rejection, and cancellation. It excludes authentication, authorization, departments, payroll, public holidays, partial days, advanced approval chains, and production deployment concerns.

## Architecture

The implementation has three boundaries:

1. `src/api` contains a FastAPI application, request/response schemas, SQLite access, and HR business rules.
2. `src/agent/services/hr_api.py` is the only agent-side HTTP client for the HR API.
3. `src/agent/tools` contains explicit LangChain tools that call the HTTP client and return structured results.

SQLite uses Python's built-in `sqlite3` module. Each operation opens a short-lived connection, foreign keys are enabled, and tests use an isolated temporary database. The API creates its tables during application startup. SQLAlchemy and migrations are intentionally deferred.

## Data Model

### Employee

- Integer `id`
- Required `first_name`, `last_name`, and unique `email`
- Optional `job_title`
- `is_active`, defaulting to true
- `created_at` and `updated_at`

### Vacation balance

- One row per employee
- Decimal-compatible numeric `available_days`, represented as a number in JSON
- New employees start with zero available days

### Vacation request

- Integer `id` and `employee_id`
- Inclusive `start_date` and `end_date`
- Computed `days`
- Optional `reason`
- Status: `pending`, `approved`, `rejected`, or `cancelled`
- `created_at` and `updated_at`

Vacation days are calendar days in this demo. Weekend and holiday calculation is out of scope.

## HTTP API

- `GET /health`
- `POST /employees`
- `GET /employees` with optional `query` and `is_active` filters
- `GET /employees/{employee_id}`
- `PATCH /employees/{employee_id}`
- `DELETE /employees/{employee_id}`
- `GET /employees/{employee_id}/vacation-balance`
- `POST /employees/{employee_id}/vacation-adjustments`
- `POST /vacation-requests`
- `GET /vacation-requests` with optional `employee_id` and `status` filters
- `GET /vacation-requests/{request_id}`
- `POST /vacation-requests/{request_id}/approve`
- `POST /vacation-requests/{request_id}/reject`
- `POST /vacation-requests/{request_id}/cancel`

Responses are JSON. Validation failures use HTTP 422, missing resources use 404, duplicate emails and invalid state transitions use 409, and business-rule failures use 400.

## Business Rules

- An inactive employee cannot submit a vacation request.
- The end date cannot precede the start date.
- A new request cannot overlap an existing pending or approved request for the employee.
- Approval fails if the available balance is insufficient.
- Approval deducts the request's days exactly once.
- Cancelling an approved request restores its days exactly once.
- Only pending requests can be approved or rejected.
- Pending or approved requests can be cancelled.
- Deleting an employee with vacation history is rejected; deactivation should be used instead.

## Agent Service and Tools

`HrApiService` reads its base URL from `HR_API_BASE_URL`, defaulting to `http://127.0.0.1:8000`. It centralizes HTTP calls, timeouts, response decoding, and API error conversion.

The initial LangChain tools are:

- `create_employee`
- `list_employees`
- `get_employee`
- `update_employee`
- `get_vacation_balance`
- `adjust_vacation_balance`
- `create_vacation_request`
- `list_vacation_requests`
- `approve_vacation_request`
- `reject_vacation_request`
- `cancel_vacation_request`

Every tool has an explicit snake_case name, a description stored outside its implementation, a Pydantic argument schema stored under `src/agent/tools/args_schemas`, and a formatter beside the tool implementation. Tools return structured dictionaries so the model can reliably inspect identifiers, statuses, and balances.

The agent receives the complete tool list and a short HR-specific system prompt. The API remains independently runnable and testable.

## Testing

Tests cover employee CRUD, vacation adjustments, request state transitions, overlap and insufficient-balance failures, HTTP client error handling, and each tool's name, description, argument schema, and formatted output. Tests do not require an OpenAI API call.

## Success Criteria

- The FastAPI server starts locally and persists data in SQLite.
- The documented HR operations work through both HTTP endpoints and LangChain tools.
- Multi-step scenarios such as creating an employee, granting days, requesting leave, approving it, and checking the remaining balance are possible.
- Unit and API tests pass without calling a language model.
