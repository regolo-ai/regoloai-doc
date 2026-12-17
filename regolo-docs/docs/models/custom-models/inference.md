---
description: "Call a deployed Regolo chat model with curl or Python using the custom inference URL and an All models key."
---

# Send requests

Wait for **Running**, then use the registered name shown in **Your Models Library**. The examples use `my-chat` from the [quick start](../custom-models.md).

Create an active [Regolo API key](../../getting-started/sign-up.md) with **All models** access. Set it in your application's environment as `REGOLO_API_KEY`. Keep the key on the server. Your Hugging Face token and management access token serve different purposes.

## Chat completions

=== "curl"

    ```bash
    curl --fail-with-body https://api.regolo.ai/custom-model/v1/chat/completions/ \
      -H "Authorization: Bearer ${REGOLO_API_KEY:?Set REGOLO_API_KEY}" \
      -H "Content-Type: application/json" \
      -d '{
        "model": "my-chat",
        "messages": [{"role": "user", "content": "What is the capital of Italy?"}],
        "max_tokens": 64
      }'
    ```

    Read the assistant's reply from `choices[0].message.content`.

=== "Python"

    Install the [Regolo client](client.md) first.

    ```python
    import os
    from regolo import RegoloClient

    chat = RegoloClient(
        api_key=os.environ["REGOLO_API_KEY"],
        chat_model="my-chat",
        alternative_url="https://api.regolo.ai/custom-model/v1",
        check_models=False,
    )
    role, answer = chat.run_chat("What is the capital of Italy?", max_tokens=64)
    print(answer)
    ```

    `check_models=False` skips catalog discovery for the explicitly named deployment.

## Adapt an existing application

Set the base URL to `https://api.regolo.ai/custom-model/v1` and the model ID to your registered name. Choose a request format supported by the deployed model and engine. The base URL already includes `/v1`.

| Task | Path relative to the base URL | Request format |
| --- | --- | --- |
| Chat | `/chat/completions` | [Chat messages](../families/completions.md) |
| Embeddings | `/embeddings` | [Embeddings](../families/embedding.md) |
| Reranking | `/rerank` | [Rerank](../families/rerank.md) |
| Image generation | `/images/generations` | [Images](../families/images.md) |
| Transcription | `/audio/transcriptions` | [Speech to text](../families/stt.md) |

## If the request fails

- **Authentication or permission error** — Check that the key is active, has **All models** access, and belongs to the account that deployed the model.
- **Model unavailable** — Check the custom base URL, spelling of the registered name, and [session status](sessions.md). A repository URL or session ID in `model` will not select the deployment.
- **Context limit exceeded** — Shorten the conversation or lower the requested output limit. The [context window](deploy.md#tune-context-and-throughput) includes both input and output.

When you finish testing, [stop the session](sessions.md#stop-a-session).
