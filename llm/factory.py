from typing import Any

def _create_ollama_model(model_name: str, temperature: float):
    from langchain_ollama import ChatOllama

    return ChatOllama(
        model=model_name,
        validate_model_on_init=True,
        temperature=temperature
    )

def _create_google_model(model_name: str, temperature: float):
    from langchain_google_genai import ChatGoogleGenerativeAI

    return ChatGoogleGenerativeAI(model='gemini-2.5-flash', temperature=temperature)

def create_model(llm_config: dict[str, Any]):
    provider = llm_config['provider']
    model = llm_config['model']
    temperature = llm_config['temperature']

    match provider:
        case 'ollama':
            return _create_ollama_model(model_name=model, temperature=temperature)
        case 'google':
            return _create_google_model(model_name=model, temperature=temperature)
        case _:
            raise ValueError(f'Unsupported LLM provider: {provider}')