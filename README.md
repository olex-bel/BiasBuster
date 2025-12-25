# Bias Buster

An AI-powered application designed to analyze text for biases using local LLMs.

## 🚀 Getting Started

This project uses **[uv](https://docs.astral.sh/uv/)** for fast Python package and project management.

### Prerequisites

Ensure you have `uv` installed. If you don't have it yet, run:

```bash
# macOS/Linux
curl -LsSf [https://astral.sh/uv/install.sh](https://astral.sh/uv/install.sh) | sh

# Windows (PowerShell)
powershell -c "ir [https://astral.sh/uv/install.ps1](https://astral.sh/uv/install.ps1) | iex"
```
### Installation
```bash
git clone https://github.com/olex-bel/BiasBuster
cd BiasBuster

# Sync dependencies (uv will automatically create a .venv)
uv sync
```

### Configuration
The application uses toml files for configuration. You can modify the settings in `config.toml` to customize the behavior of the application.

```toml
[app]
window_geometry = "600x400"
font_family = "Arial"
font_size_main = 12
font_size_ui = 8

[llm]
provider = "ollama"
model = "llama3.1:8b"
temperature = 0.7
```

The app supports multiple LLM providers. Configure the provider and model in `config.toml` under the `[llm]` section. The `provider` value selects the backend (e.g. `ollama` or `google`) and `model` must match a model available to that provider.

- provider: "ollama" or "google"
- model: provider-specific model identifier (e.g. `llama3.1:8b` for Ollama or `gemini-2.5-flash` for Google Gemini)

Notes:
- For Ollama, ensure the model is installed/available locally (e.g. `ollama pull llama3.1:8b`).
- For Google, you must configure an API key. Add it to your environment (see `.env.example` for a sample key name and format):
- Model names and availability depend on the provider — consult the provider docs for valid model identifiers.

### Running the Application

To start the Bias Buster application, run:

```bash
uv run main.py
```