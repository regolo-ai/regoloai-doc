---
description: "Authenticate and use the Regolo management API to register models, deploy GPU sessions, check readiness, and read billing."
---

# Management API

Use `https://devmid.regolo.ai` for model registration and GPU sessions. Use the separate [inference URL and API key](inference.md) for predictions. All paths below are relative to the management URL. Send JSON bodies with `Content-Type: application/json`.

## Authentication

1. Send `POST /auth/login` with your Regolo account's `username` and `password` as JSON strings.
2. Use the returned `access_token` in the `Authorization: Bearer <access_token>` header on subsequent requests. Keep tokens out of logs.
3. Before expiry, send `POST /auth/refresh` with the current bearer header and a JSON body containing `refresh_token`. Save the new tokens. If refresh is rejected, log in again.

The examples below assume you have stored the management access token in `REGOLO_ACCESS_TOKEN`.

## Models

| Method and path | Purpose |
| --- | --- |
| `POST /models/load` | Register a Hugging Face revision and start its scan. |
| `GET /models` | List your registrations and their stored names. |
| `GET /models/{model}` | Read a registration by name, including its revision, scan result, and available weight files. |
| `DELETE /models/{model}` | Remove a registration by name after stopping its sessions. |

```bash
curl --fail-with-body https://devmid.regolo.ai/models/load \
  -H "Authorization: Bearer ${REGOLO_ACCESS_TOKEN:?Set REGOLO_ACCESS_TOKEN}" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "my-chat",
    "provider": "huggingface",
    "url": "https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct"
  }'
```

Optional fields are `revision` (branch, tag, or commit) and `api_key` (Hugging Face token). Use the returned `name` for subsequent operations. Check `GET /models/my-chat` until `scan_status` is `safe`. Review [scan and capacity guidance](register.md#read-the-scan-result) before deploying.

## Deployments

1. Call `GET /inference/gpus`. Select an available `InstanceType` and check its `PriceEUR`.
2. Send **one** of the following bodies to `POST /inference/load`. Replace `GPU_INSTANCE_TYPE` with your selection. This starts a billable deployment.
3. Save the returned `session_id`. A successful load response acknowledges the request. Poll `GET /runtime/status?model_inference_id=42` with your ID until `status` is `running`. Stop polling on [terminal states](sessions.md#check-a-session).

=== "vLLM"

    ```json
    {
      "model_name": "my-chat",
      "gpu": "GPU_INSTANCE_TYPE",
      "engine": "VLLM",
      "max_model_len": 4096,
      "vllm_config": {"max_num_seqs": 8}
    }
    ```

=== "llama.cpp"

    Replace the example name and file with your GGUF registration and an exact relative path from its `weight_files`. For split weights, select the first shard.

    ```json
    {
      "model_name": "my-gguf",
      "gpu": "GPU_INSTANCE_TYPE",
      "engine": "LlamaCpp",
      "llamacpp_config": {"model_file": "weights/model-Q4_K_M.gguf"}
    }
    ```

=== "SGLang"

    ```json
    {
      "model_name": "my-chat",
      "gpu": "GPU_INSTANCE_TYPE",
      "engine": "SGLang",
      "sglang_config": {"dtype": "auto"}
    }
    ```

Use the top-level `max_model_len` for context length and `gpu_plan_config` for [replica settings](deploy.md#control-replica-count). Engine names are case-sensitive. Check the [public schema](https://devmid.regolo.ai/openapi.json) for supported options.

### Stop a deployment

Find the ID in `GET /inference/loaded-models` if needed. Send `POST /inference/unload` with the session ID as an integer, replacing `42` below.

```json
{"session_id": 42}
```

Check runtime status to confirm the session ended. If a load request times out, inspect open sessions and history before retrying.

## Session history

| GET path | Result |
| --- | --- |
| `/runtime/status?model_inference_id=42` | Current or final state of one session. |
| `/runtime/billing?model_inference_id=42` | [Lifetime usage and cost](sessions.md#understand-the-cost) for one session. |
| `/inference/sessions` | Session history, newest first. Defaults to all dates. |
| `/inference/sessions/42/scaling` | Replica intervals. Pass the returned `next_cursor` as `after` for the next page. |
| `/inference/user-status` | Account usage and status, defaulting to the current UTC month. Requires `model:write`. |

For example, `GET /inference/sessions?month=102026&include_billing=true&limit=50` returns up to 50 sessions for October 2026. Preserve the filters and pass `next_cursor` as `before_session_id` until the cursor is null. The response's `total_cost` covers only that page.

Use either `month` in `MMYYYY` format or both `time_range_start` and `time_range_end` with explicit time zones. Session history excludes the end boundary. To investigate failures, use `status=error&include_status=true&include_error=true`.

## Common errors

| HTTP status | What to check |
| --- | --- |
| 401 | Refresh the management token or log in again. |
| 403 | Check the account's permissions and access to the requested operation. |
| 404 | Verify the stored name or session ID against your account's records. |
| 409 | Read the conflict detail. For a duplicate name, reuse the existing registration or choose another name. |
| 422 | Inspect the validation detail for the field name, expected type, or incompatible engine option. |
