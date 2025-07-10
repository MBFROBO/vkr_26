import yaml
from yaml import load
from pathlib import Path

confs = {}
with open(Path(__file__).parent.absolute() / Path("config.yaml"), "r") as f:
    confs = load(f, yaml.Loader)


CHUNCKS_PATH = "data/chunks_google_drive.jsonl"
EMBEDDINGS_PATH = "embeddings/embeddings_google_drive.jsonl"
EMBEDDINGS_OPENAI_PATH = "embeddings/embeddings_google_drive_hf.jsonl"

MODEL_NAME = confs["LLM_model"]["model"]
MODEL_URL = confs["LLM_model"]["url"]
MODEL_API_KEY = confs["LLM_model"]["api_key"]
MODEL_EMBEDDINGS_KEY = confs["LLM_model"]["embeddings_api_key"]
