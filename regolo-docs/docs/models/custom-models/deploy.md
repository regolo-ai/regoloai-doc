---
description: "Choose a GPU, configure vLLM, llama.cpp or SGLang, and set replica limits for a custom model."
---

# Deployment settings

In **Inference → Your Models Library**, select **Deploy Model** and then **Proceed**. Review the settings before you confirm the deployment.

## How long does startup take?

Check which step you are waiting for. **Queued** or **Scanning** means the registration is still being checked. **Starting** means you have requested a GPU session. Wait for **Running** before you send a test request.

The **Wait for Ready** column reflects the [whole repository at the registered revision](register.md#what-does-the-scan-cover). The Q4_K_M selection applies to deployment only.

In a recent benchmark, five GGUF deployments on the `ECS1GPU2` plan reached **Running** and returned a successful short chat reply. The tests used Q4_K_M weights, a 4,096-token context, and five-second status polling. Times below are rounded observations from individual runs. Other plans, models, and workloads can take longer.

| Model | Registration | Wait for Ready after registration | Deploy to Running |
| --- | --- | ---: | ---: |
| Qwen2.5 0.5B Instruct | First in test | 11 min 55 s | 13 min 04 s |
| Qwen2.5 Coder 1.5B Instruct | First in test | 20 min 25 s | 18 min 50 s |
| Qwen2.5 3B Instruct | First in test | 19 min 17 s | 3 min 14 s |
| Qwen2.5 0.5B Instruct | Same revision again | Under 1 s | 19 min 20 s |
| Gemma 3 1B IT | Same revision again | Under 1 s | 3 min 29 s |

A quick registration can still be followed by a long startup. For example, the second Qwen2.5 0.5B registration was ready on the first check, but the GPU session took about 19 minutes to start. If your client times out, [check the existing session](sessions.md#check-a-session) before starting another one.

## Size the GPU plan

Check GPU count, GPU memory, region, availability, and hourly price. Allow space for model weights and the context of simultaneous requests. Longer prompts, longer answers, and higher concurrency all increase memory requirements.

In the [GPU catalog](api.md#deployments), use `Details.TotalGpuMemoryInMiB` for GPU memory. `MemoryGiB` is system RAM. Choose an entry with `Available` set to `true` and use its `InstanceType` as `gpu`.

## Choose an engine

| Model | Dashboard | Management API |
| --- | --- | --- |
| Compatible standard weights | vLLM by default | `VLLM` with optional `vllm_config` |
| GGUF weights | llama.cpp when GGUF files are detected | `LlamaCpp` with required `llamacpp_config.model_file` |
| SGLang-compatible weights | Use the SDK, CLI, or API | `SGLang` with optional `sglang_config` |

For GGUF, check **GGUF model file**. A single option is preselected. If several quantizations are available, choose one that fits your GPU. For a split model, select the first shard (for example, `model-00001-of-00003.gguf`). The remaining shards load with it.

Direct API requests default to `VLLM` even for GGUF. Set the exact engine name and pass only its matching configuration. See [example request bodies](api.md#deployments).

## Tune context and throughput

Start with the model defaults. Change one setting at a time and test with representative requests.

- **Max total tokens** covers the prompt and generated answer together. With a 4,096-token context and a 3,072-token prompt, at most 1,024 tokens remain for output, including any additional formatting overhead in the total.
- **Max sequences** limits how many sequences vLLM processes per iteration. Reduce it if concurrent requests exhaust GPU memory.
- **Max batched tokens** limits tokens processed in one iteration. It controls batching separately from the context limit for one request.
- **Auto tool choice** requires a compatible model and parser. Choose the **Tool call parser** that matches the model's output format.

Custom chat template overrides and speculative decoding settings are currently unavailable. Leave these fields unset.

If startup fails, check **Archive** for the error before changing plans. For a memory error, reduce context or concurrency, choose smaller weights, or select more GPU memory.

## Control replica count

The default is one replica. Each replica uses the selected GPU plan. A plan with multiple GPUs is still one replica.

Dashboard replication controls are available to early-access users. If you see **Coming soon**, use the default settings. Where enabled, the dashboard keeps a minimum of one and allows a maximum of up to ten.

For API deployments, set `gpu_plan_config` where supported.

| Field | Effect |
| --- | --- |
| `min_replicas` | Minimum replicas to keep ready. Zero allows an idle deployment to scale to zero. |
| `max_replicas` | Upper bound. Must be at least one and at least the minimum. |
| `target_requests` | Target average active requests per replica. Use a positive integer. |
| `scale_down_delay_seconds` | Delay before reducing replicas. Zero allows immediate scale-down. |

Scaling to zero keeps the session open. The next request may take longer while a replica starts. Checking session status alone does not warm up the model. [Stop the session](sessions.md) when you no longer need it.
