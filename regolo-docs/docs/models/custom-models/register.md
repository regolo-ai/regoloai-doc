---
description: "Choose a Hugging Face repository, set its name and access token, and resolve scan results."
---

# Register a model

In [Custom Models](https://dashboard.regolo.ai/custom-models), select **Add Model**. Use the repository root URL, such as `https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct`. Leave out file paths and branch URLs. For GGUF repositories, you choose the file [during deployment](deploy.md#choose-an-engine).

## Name and access

Review the suggested **Model Name** before saving. Choose a unique name of 1–20 characters. Lowercase letters and digits separated by single hyphens work across the dashboard, SDK, and CLI. Use the name shown in **Your Models Library** for all subsequent requests.

| Repository | What to enter in **Hugging Face Access Token** |
| --- | --- |
| Public | Optional. A token can help avoid Hugging Face download limits for large models. |
| Private | A [Hugging Face token](https://huggingface.co/settings/tokens) with read access to that repository. |
| Gated | First accept the model terms and obtain access on Hugging Face. Use a token from the approved account. |

Select **Add Model** to start the scan. You can leave the page and return to check its progress.

## What does the scan cover?

Regolo scans the **entire Hugging Face repository at the registered revision**. If the repository contains several GGUF quantizations, the scan covers all of them. You choose which one to run later, during deployment.

A small model file can therefore take a while to clear the scan. To estimate the wait, check the total size and number of files under **Files and versions** on Hugging Face. For GPU sizing, focus on the [weights you plan to serve and the context you need](deploy.md#size-the-gpu-plan).

## Read the scan result

| Dashboard | API `scan_status` | What to do |
| --- | --- | --- |
| Queued or Scanning | `pending`, `scanning` | Wait for the scan to finish. |
| Ready | `safe` | Check capacity and [choose a GPU](deploy.md). |
| Needs Credentials | `awaiting_credentials` | Verify repository access and token permissions. Register again with a valid token using a new name. |
| Too Large | `capacity_blocked_state` | Choose a smaller model. A different GPU plan cannot lift the service limit. |
| Blocked | `unsafe` | Open the scan details and use another revision or model. |
| Inconclusive or Scan Error | `inconclusive`, `error` | Open the details and review the report if available. Contact support if the issue persists. |

A successful scan does not guarantee that the model fits the selected GPU. For API workflows, also check `capacity_status`, `capacity_reason`, and `recommended_action` in the [model details](api.md#models).

If capacity is `requires_approval`, contact support with the registered name. For `unsupported` or `hard_limit_exceeded`, review the reason and select a smaller or compatible model.

## Use a different revision

Registration pins a commit. Later updates to the Hugging Face repository leave your registration unchanged. To select a branch, tag, or commit, use the [CLI](client.md) or the `revision` field in the [API](api.md#models). Omitting it selects the latest revision at registration time.

Register the replacement under a new name, wait for the scan, and test the new deployment. Update the `model` value in your application before stopping the previous session. Both deployments can incur charges while running. Use **Delete Model** only when you no longer need the old registration.
