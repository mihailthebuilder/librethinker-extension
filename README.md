# LibreThinker

LibreThinker is a LibreOffice Writer extension that brings AI-assisted text 
editing directly into your sidebar. It integrates an LLM to help you rewrite, improve, 
and edit text without leaving your document.

You can use a free online LLM (no signup required), self-hosted Ollama, or bring your API key (ChatGPT/OpenAI, Mistral, Groq, etc).

![Screenshot](./screenshot.png)

## Quickstart

Download the latest extension file (.oxt) from the [releases page](https://github.com/mihailthebuilder/librethinker-extension/releases/). Open LibreOffice Writer, go to *Tools > Extension Manager > Add*, and select the downloaded .oxt file to install.

Open the sidebar in LibreOffice; you should see the lightbulb icon for the extension. Click the icon to open the extension panel, then you're ready to start using the free model!

## Settings

The BYOK/Ollama Settings section of the panel is where you set the model ID, model URL, API key and thinking. Changes
apply from your next prompt; click *Save settings* to keep them for future sessions.

## Bring your API key

You can connect to a wide range of LLM APIs using your own API key.

Go to [LiteLLM's model directory](https://models.litellm.ai/), and find the model that you wish to connect to. Copy its value from the `Model` column - eg `gpt-5.2`, or `mistral/mistral-medium`.

Go back to the extension, and set the value as the model ID in the Optional Settings section. Then set the API key in that section as well.

The extension will now use the LLM vendor's API, with your key, to generate the text.

**Note:** some vendors (e.g. OpenAI) may reject your key if your account has multi-factor authentication (MFA) enabled, because requests come from LibreThinker's server. You'd have to disable MFA, which makes your account less secure.

## Ollama

In the BYOK/Ollama Settings, set the model ID with the `sh/` prefix; for example, `sh/gemma3:1b` to use the `gemma3:1b` Ollama model. (The older `sh/ollama/` prefix still works but is deprecated.)

By default, the extension sends the request to `http://localhost:11434/api/chat`. You can change the URL by
setting a value in the `Model URL` input.

Values in the `Model API key` will be passed in the `Authorization: Bearer $API_KEY` header. This is useful
if you're self-hosting on a remote machine, and you want to verify requests to that endpoint before
processing them.

## LM Studio and other OpenAI-compatible servers

The self-hosted path also works with any OpenAI-compatible chat endpoint (LM Studio, llama.cpp, vLLM, etc).
Set the model ID with the `sh/` prefix (e.g. `sh/google/gemma-4-e4b`), and set the
`Model URL` to the server's OpenAI-compatible chat completions endpoint. The longer `sh/ollama/` prefix
also routes to the self-hosted path, but is deprecated; prefer `sh/`.

For LM Studio, that URL is `http://127.0.0.1:1234/v1/chat/completions` (not its native `/api/v1/chat`).

## Thinking

Some models "think" before they answer, which can improve the reply but makes it slower. The `Thinking` field in
the BYOK/Ollama Settings controls this for self-hosted models. Leave it empty to use the model's default.

What you can enter depends on your setup:

| Setup | What to enter |
|---|---|
| Ollama (default URL, or a `Model URL` ending in `/api/chat`) | `false` to turn thinking off, `true` to turn it on, or a level such as `low`, `medium` or `high` |
| LM Studio, llama.cpp, vLLM and other servers with a `Model URL` ending in `/chat/completions` (including Ollama's) | `none` to turn thinking off, or a level such as `low`, `medium` or `high` |
| Bring your API key (BYOK) | Not supported yet; the field is ignored |
| Free model | Not supported; the field is ignored |

Your value is sent as the `think` field to Ollama, and as `reasoning_effort` to `/chat/completions` URLs.

Supported values vary by model and server, so check their documentation:

- **Ollama**: see the [thinking docs](https://docs.ollama.com/capabilities/thinking). Some models only support on and
  off, some only support levels and can't be turned off completely, and some can't think at all.
- **vLLM**: see [reasoning outputs](https://docs.vllm.ai/features/reasoning_outputs.html).
- **llama.cpp**: see the [server docs](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md).
- **LM Studio**: support depends on the version and model. If the field has no effect, change the setting in LM
  Studio itself.

If you get an error after setting a value, the model or server probably doesn't support it. Clear the field to go back
to the default.

## Why does LibreThinker include a list of root certificates?

LibreOffice's Python can only use root certificates that are already installed on your system, and on some computers the ones it needs are missing. LibreThinker therefore includes Mozilla's public list, with the certificates unmodified, from the [certifi](https://pypi.org/project/certifi/) project.

It's used alongside your system's own list, only for connections to LibreThinker's server, and doesn't change your system's settings. Self-hosted connections use your system's list only. Certificates are still fully checked.

## Buy me a coffee

You can leave a tip at https://ko-fi.com/mihailmarian to support my work.

## License

See [license.txt](./extension/registration/license.txt) for license.

## More info

Check out the project's site [librethinker.com](https://librethinker.com)