---
description: "Register a Hugging Face model, deploy it on a Regolo GPU, send a chat request, and stop the session."
---

# Custom Models

Use **Custom Models** to serve a model from Hugging Face under a name you choose. A **registration** saves a specific revision in your library. A **deployment** starts a GPU session for that revision. You can stop the session and deploy the same registration again later.

This walkthrough uses a chat model. For automation, see the [Python SDK and CLI](custom-models/client.md) or the [Management API](custom-models/api.md).

## Add a model

1. Open [Custom Models](https://dashboard.regolo.ai/custom-models) and select **Add Model**.
2. Paste a **Hugging Face URL**, for example `https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct`.
3. Set **Model Name** to `my-chat`. For a private or gated repository, supply a [Hugging Face access token](custom-models/register.md) with read access.
4. Select **Add Model**. In **Inference → Your Models Library**, wait for **Ready**. If the scan stops, [check the status badge](custom-models/register.md#read-the-scan-result).

## Start a GPU session

1. Select **Deploy Model** beside `my-chat`. Review the model and pricing information, then select **Proceed**.
2. Choose an available [GPU plan](custom-models/deploy.md). For this example, keep the default engine settings.
3. Check the hourly price and select **Deploy Model** to start the session. Complete any account activation or payment prompts.
4. Wait for **Running** in the **Inference** tab. **Ready** means the model passed its scan. **Running** means you can send requests.

!!! tip "Allow time for both steps"
    Registration and deployment have separate waits. The waiting time, may be about **20–35 minutes** after registration began. For a scheduled demo, deploy early and send a test request before you start. See [startup timings](custom-models/deploy.md#how-long-does-startup-take).

## Test and stop

Use **Copy Example CURL to Clipboard** beside the deployed model or follow [Send Requests](custom-models/inference.md). Use an active Regolo API key with **All models** access.

!!! warning "Stop the session when you finish"
    Select **Stop Model** in your library and check the session in **Archive**. Closing the browser leaves the session open. Running replicas accrue [usage charges](custom-models/sessions.md) even between requests.
