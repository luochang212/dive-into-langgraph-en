## Local Deployment of `qwen3:4b` with Ollama

Below is an example using macOS; the steps for other desktop systems are similar.

### 1. Install Ollama

- **Visit the official site**: `https://ollama.com`
- **Download and install** the installer package for your system (macOS/Windows/Linux)
- After the installation completes, the `ollama` command is available in the terminal

### 2. Download the `qwen3:4b` model

Run this in the terminal:

```bash
ollama pull qwen3:4b
```

Wait for the model download to complete.

### 3. Start the Ollama service

#### 3.1 Local use only

```bash
OLLAMA_HOST=127.0.0.1:11435 ollama serve
```

This command provides the HTTP interface at `http://127.0.0.1:11435`, which is consistent with Gradio's local Ollama configuration.

#### 3.2 LAN access (reachable by other machines / Docker)

```bash
OLLAMA_HOST=0.0.0.0:11435 ollama serve
```

Then, on another machine, you can access it with this machine's IP and the port `11435`.

### 4. Quick API test

```bash
curl http://127.0.0.1:11435/api/generate -d '{
  "model": "qwen3:4b",
  "prompt": "Introduce yourself in one sentence."
}'
```

If you see streaming content coming back, the local qwen3:4b + Ollama service is working properly.

### 5. Start the Gradio app

Run this in the app directory:

```bash
cd app
uv sync
uv run app.py --provider ollama
```

You can also call it directly from Python:

```python
from langchain_openai import ChatOpenAI

llm = ChatOpenAI(
    model="qwen3:4b",
    base_url="http://127.0.0.1:11435/v1",
    api_key="-",
)

resp = llm.invoke("Introduce yourself in one sentence.")
print(resp.content)

# for chunk in llm.stream("Introduce yourself in one sentence."):
#     print(chunk.content, end="", flush=True)
```
