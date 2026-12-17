---
description: "Use the Regolo CLI or Python management client to register, deploy, monitor, and unload a custom model."
---

# Python SDK and CLI

Install the Regolo package in a Python 3.12 or newer environment. The examples use the interface from version 1.14.0.

```bash
python -m pip install regolo
```

Choose one workflow below. Both use your Regolo account to manage deployments. To query a running model, use a separate [inference API key](inference.md).

## Command line

### Register and check the model

```bash
regolo auth login
regolo models register --name my-chat \
  --url https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct
regolo models list
```

Login prompts for your credentials and saves tokens locally. To pin a particular commit, add `--revision` followed by its SHA to the registration command. If you already registered the model in the dashboard, skip registration and use its stored name below.

```bash
regolo models wait my-chat
regolo models details my-chat --format json
regolo inference gpus --format json
```

Review the [scan result](register.md#read-the-scan-result) and check the price of an available GPU before continuing.

### Deploy and test

This command prompts for a GPU and starts a **billable deployment**. Save the returned `session_id`.

```bash
regolo inference load my-chat --wait
```

For non-interactive selection, supply `--gpu` followed by the plan's `InstanceType`. If waiting times out, run `regolo inference loaded` to find the session before trying another load.

Replace `42` with your session ID. Once the status is `running`, [send a test request](inference.md).

```bash
regolo inference session-status 42
regolo inference billing 42
```

### Stop and verify

```bash
regolo inference unload 42
regolo inference details 42
regolo auth logout
```

Logging out clears local tokens. It does not stop running sessions.

## Python

This interactive example uses an existing registration named `my-chat`. It waits for the scan, lists available GPU plans, and asks you to choose one. Press Enter at the GPU prompt to exit without deploying.

```python
from getpass import getpass
from regolo import ModelManagementClient

with ModelManagementClient() as client:
    client.authenticate(input("Regolo username: "), getpass("Password: "))
    name = "my-chat"
    model = client.wait_for_scan(name)
    if model.get("capacity_status") in {"requires_approval", "unsupported", "hard_limit_exceeded"}:
        raise SystemExit(model.get("capacity_reason") or "Check model capacity.")
    plans = {
        g["InstanceType"]: g
        for g in client.get_available_gpus()["gpus"]
        if g["Available"]
    }
    for gpu, plan in plans.items():
        print(gpu, plan["Region"], plan["PriceEUR"], "EUR per replica-hour")
    gpu = input("InstanceType to deploy (Enter to cancel): ").strip()
    if gpu not in plans:
        raise SystemExit("No available plan selected.")

    session = client.load_model_for_inference(name, gpu=gpu)
    if session.get("success") is False or not session.get("session_id"):
        raise SystemExit("Check open sessions before retrying.")
    session_id = session["session_id"]
    print("Session:", session_id)
    try:
        client.wait_for_inference(session_id)
        input("Running. Send a test request, then press Enter to stop. ")
    finally:
        client.unload_model_from_inference(session_id)
```

Send the [test request](inference.md) from another terminal while the script waits. The cleanup block requests an unload even if the readiness check fails. If the process is killed or the network drops, verify the session in **Archive**.

To register from Python, replace the line `name = "my-chat"` with the following code, indented inside the `with` block. Run it once per new name. Set `HF_TOKEN` only if you want to supply a Hugging Face token.

```python
import os

result = client.register_model(
    name="my-chat",
    url="https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct",
    api_key=os.getenv("HF_TOKEN"),
)
name = result["name"]
```

## Handle interruptions

- `ModelNotReadyError` exposes the scan or runtime response in `.state`. Review the reason before retrying.
- `TimeoutError` ends the wait. The session can remain open unless you unload it.
- `RegoloAPIError` exposes the HTTP status in `.response.status_code` and the service message in `.detail`. After a network or server error, inspect the library or open sessions before repeating a registration or deployment.
