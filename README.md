# LibreThinker

LibreThinker is a LibreOffice Writer extension that brings AI-assisted text 
editing directly into your sidebar. It integrates an LLM to help you rewrite, improve, 
and edit text without leaving your document.

You can use a free online LLM (no signup required), self-hosted Ollama, or bring your API key (ChatGPT/OpenAI, Mistral, Groq, etc).

![Screenshot](./screenshot.png)

## Quickstart

Download the latest extension file (.oxt) from the [releases page](https://github.com/mihailthebuilder/librethinker-extension/releases/). Open LibreOffice Writer, go to *Tools > Extension Manager > Add*, and select the downloaded .oxt file to install.

Open the sidebar in LibreOffice; you should see the lightbulb icon for the extension. Click the icon to open the extension panel, then you're ready to start using the free model!

## Bring your API key

You can connect to a wide range of LLM APIs using your own API key.

Go to [LiteLLM's model directory](https://models.litellm.ai/), and find the model that you wish to connect to. Copy its value from the `Model` column - eg `gpt-5.2`, or `mistral/mistral-medium`.

Go back to the extension, and set the value as the model ID in the Optional Settings section. Then set the API key in that section as well.

The extension will now use the LLM vendor's API, with your key, to generate the text.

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

## Disable thinking

Some self-hosted models "think" before they answer, which can be slow. Tick *Disable thinking* in the
BYOK/Ollama Settings to turn this off for quicker replies. It applies from your next prompt; click *Save settings* to keep it
for future sessions.

This works with Ollama and with OpenAI-compatible servers that support `reasoning_effort: "none"`. Some models can't
turn thinking off completely. The setting has no effect on the free model or on models used with your own API key.

## Buy me a coffee

You can leave a tip at https://ko-fi.com/mihailmarian to support my work.

## License

See [license.txt](./extension/registration/license.txt) for license.

## More info

Check out the project's site [librethinker.com](https://librethinker.com)