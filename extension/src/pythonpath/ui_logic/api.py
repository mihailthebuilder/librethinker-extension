import urllib.request
import urllib.error
import json
import platform
from dataclasses import dataclass
import random
import time
import uuid
import base64
import os
from urllib.parse import urlsplit

from .net import ConnectionFailed, fetch_json


@dataclass
class JobResult:
    latestExtensionVersion: str
    status: str
    response: str
    statusInfo: str


@dataclass
class LtClientResponse:
    latestExtensionVersion: str
    success: bool
    response: str = ""
    message: str = ""


@dataclass
class OllamaClientResponse:
    success: bool
    response: str = ""
    message: str = ""


class LtClient:
    def __init__(
        self,
        extensionVersion: str,
    ):
        self.requestId = str(uuid.uuid4())
        self.base_headers = {
            "Content-Type": "application/json",
            "X-Client-Request-ID": self.requestId,
            "X-Client-Platform": platform.platform(),
            "X-Extension-Version": extensionVersion,
        }
        self.baseUrl = "https://api.librethinker.com/api/v1/jobs/"
        self.clientSecret = (
            base64.urlsafe_b64encode(os.urandom(16)).decode("utf-8").rstrip("=")
        )

    def baseHeaders(self):
        return self.base_headers.copy()

    def getAnswer(
        self,
        inputPrompt: str,
        docText: str,
        apiKey: str,
        model: str,
    ) -> LtClientResponse:
        CHARACTER_LIMIT = 110_000
        if len(docText + inputPrompt) > CHARACTER_LIMIT:
            raise Exception(
                f"Input text is too long ({len(docText) + len(inputPrompt)} characters).\nPlease reduce the size to under {CHARACTER_LIMIT} characters."
            )

        if len(model) > 0:
            if not (len(apiKey) > 5 and len(apiKey) <= 255):
                raise Exception(
                    f"Model ID is provided but API key has invalid value {apiKey}."
                )

        if len(apiKey) > 0:
            if not (len(model) >= 5 and len(model) <= 100):
                raise Exception(
                    f"API key is provided but Model ID has invalid value {model}."
                )

        jobId = self.initJob(
            inputPrompt=inputPrompt, docText=docText, apiKey=apiKey, model=model
        )

        timeout_seconds = 180
        start_time = time.monotonic()

        delay = 2
        max_delay = 30

        while time.monotonic() - start_time < timeout_seconds:
            # Randomized jitter aroudn sleep time
            sleep_time = delay + random.uniform(0, delay)

            # Don't sleep past the total timeout
            remaining = timeout_seconds - (time.monotonic() - start_time)
            if remaining <= 0:
                break

            time.sleep(min(sleep_time, remaining))
            delay = min(delay + 2, max_delay)

            result = self.getJobResult(jobId)
            if result.status == "successful":
                return LtClientResponse(
                    response=result.response,
                    latestExtensionVersion=result.latestExtensionVersion,
                    success=True,
                )

            if result.status == "failed":
                message = "Failed to get response from LLM."
                if len(result.statusInfo) > 0:
                    message += " " + result.statusInfo

                return LtClientResponse(
                    latestExtensionVersion=result.latestExtensionVersion,
                    success=False,
                    message=message,
                )

        return LtClientResponse(
            latestExtensionVersion=result.latestExtensionVersion,
            success=False,
            message="LLM took too long to answer.",
        )

    def initJob(
        self,
        inputPrompt: str,
        docText: str,
        apiKey: str,
        model: str,
    ) -> str:
        body = {
            "prompt": inputPrompt,
            "text": docText,
            "clientSecret": self.clientSecret,
        }

        headers = self.baseHeaders()
        if len(apiKey) > 0 and len(model) > 0:
            headers["X-Third-Party-Key"] = apiKey
            body["model"] = model
            appendUrl = "byok"
        else:
            appendUrl = "free"

        initJobReq = urllib.request.Request(
            self.baseUrl + appendUrl,
            data=json.dumps(body).encode("utf-8"),
            method="POST",
            headers=headers,
        )

        data, _ = self.send(initJobReq)
        return data["jobId"]

    @staticmethod
    def send(req: urllib.request.Request):
        try:
            return fetch_json(req, timeout=30, use_bundled_roots=True)
        except urllib.error.HTTPError as e:
            if e.code == 403:
                raise ConnectionFailed(
                    "The LibreThinker server refused this request. Your network may "
                    "be blocked; contact us through librethinker.com if this keeps "
                    f"happening.\n\nDetails: {e}"
                ) from e
            raise

    def getJobResult(self, jobId: str) -> JobResult:
        data = json.dumps({"jobId": jobId, "clientSecret": self.clientSecret}).encode(
            "utf-8"
        )

        jobResultReq = urllib.request.Request(
            self.baseUrl + "fetch",
            method="POST",
            data=data,
            headers=self.baseHeaders(),
        )

        data, headers = self.send(jobResultReq)

        return JobResult(
            latestExtensionVersion=headers["Client-Version-Latest"],
            status=data["status"],
            response=data["response"],
            statusInfo=data["statusInfo"],
        )


class OllamaClient:
    def getAnswer(
        self,
        userPrompt: str,
        text: str,
        model: str,
        modelUrl: str,
        apiKey: str,
        thinking: str = "",
    ) -> OllamaClientResponse:
        try:
            url = modelUrl if len(modelUrl) > 0 else "http://localhost:11434/api/chat"

            body = {
                "model": model,
                "stream": False,
                "messages": [
                    {
                        "role": "system",
                        "content": "This content is from a LibreOffice Writer document. You are a helpful assistant that helps the user edit the document as requested.",
                    },
                    {
                        "role": "user",
                        "content": f"Instruction:\n{userPrompt}\n\nText:\n{text}",
                    },
                ],
            }
            if thinking.strip():
                body.update(self.thinking_params(url, thinking.strip()))

            headers = {"Content-Type": "application/json"}
            if len(apiKey) > 0:
                headers["Authorization"] = f"Bearer {apiKey}"

            req = urllib.request.Request(
                url,
                data=json.dumps(body).encode("utf-8"),
                method="POST",
                headers=headers,
            )

            data, _ = fetch_json(req)

            answer = self.extract_answer(data)
            return OllamaClientResponse(success=True, response=answer)
        except urllib.error.HTTPError as e:
            message = f"HTTP Error {e.code}: {e.reason}"
            errorBody = e.read().decode("utf-8", errors="replace")
            if errorBody:
                message += f"\n{errorBody}"
            return OllamaClientResponse(success=False, message=message)
        except Exception as e:
            return OllamaClientResponse(success=False, message=str(e))

    @staticmethod
    def thinking_params(url: str, thinking: str) -> dict:
        # Sent as typed; the server rejects values it doesn't support.
        # OpenAI-compatible endpoints, including Ollama's own, don't read "think".
        if urlsplit(url).path.rstrip("/").endswith("/chat/completions"):
            return {"reasoning_effort": thinking}
        # Ollama only accepts on/off as real booleans, not as strings.
        booleans = {"true": True, "false": False}
        return {"think": booleans.get(thinking.lower(), thinking)}

    @staticmethod
    def extract_answer(data: dict) -> str:
        # OpenAI-compatible servers (LM Studio, llama.cpp, vLLM, ...) nest the
        # reply under choices[]; Ollama's /api/chat returns it at the top level.
        if "choices" in data:
            return data["choices"][0]["message"]["content"]
        return data["message"]["content"]
