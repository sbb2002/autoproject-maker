import yaml
import logging
from pathlib import Path
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_anthropic import ChatAnthropic
from langchain_ollama import ChatOllama

# LLM API에 접근하기 위한 api key를 불러오는 메서드
def get_apikeys():
    """LLM API에 접근하기 위해 .env에 기록된 API KEY를 모두 불러오는 메서드.
    현재 키값을 필요로 하는 API는 아래와 같음.
    * Gemini: `GEMINI_API_KEY`, `GOOGLE_API_KEY`
    * Claude: `ANTHROPIC_API_KEY`
    """
    import os
    from dotenv import load_dotenv
    load_dotenv()
    os.environ["GOOGLE_API_KEY"] = os.getenv('GEMINI_API_KEY')

# YAML 파일을 불러오는 메서드
def load_role_config(filename: str) -> dict:
    """
    yaml파일로부터 agent의 역할을 불러오는 메서드.
    
    Args:
        filename: yaml 파일명. prompts 폴더 내에 위치한 파일이어야 함.
        
    Returns:
        config: yaml 파일의 내용을 dict 형태로 반환.
    """
    current_path = Path(__file__)
    role_path = current_path.parents[1] / 'roles' / filename
    with open(role_path, 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)
    return config


# 모델을 불러오는 메서드
def get_llm_model(model: str):
    """지정된 모델을 불러오는 메서드."""
    if "gemini" in model.lower():
        try:
            logging.info("")
            return ChatGoogleGenerativeAI(model=model)
        except:
            error_url = "https://ai.google.dev/gemini-api/docs/models"
            error_msg = f"Invalid model. Please visit `{error_url}`, and confirm the model's name."
            raise Exception(error_msg)
    elif "claude" in model.lower():
        try:
            return ChatAnthropic(model=model)
        except:
            error_url = "https://platform.claude.com/docs/en/about-claude/models/overview"
            error_msg = f"Invalid model. Please visit `{error_url}`, and confirm the model's name."
            raise Exception(error_msg)
    else:
        try:
            if model.lower() == "ollama":
                light_model_for_test = "fervent_mcclintock/Qwen2.5-Coder-0.5B-Instruct:Q4_K_M"
                logging.info(f"Model `ollama` was detected. Set `{light_model_for_test}` as the default model.")
                return ChatOllama(model=light_model_for_test)
            return ChatOllama(model=model)
        except:
            error_treat1 = "Please ask the ollama-server administrator."
            error_treaet2 = "If you are administrator, you could know models by typing `ollama list` at cmd."
            error_msg = f"Invalid model. {error_treat1} {error_treaet2}"
            raise Exception(error_msg)