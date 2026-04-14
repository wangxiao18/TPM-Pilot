"""Prompt template loader - loads YAML prompt templates"""
import yaml
from pathlib import Path

PROMPTS_DIR = Path(__file__).parent / "prompts"


def load_prompt(name: str) -> str:
    """Load a prompt template by name from YAML files"""
    prompt_file = PROMPTS_DIR / f"{name}.yaml"
    if prompt_file.exists():
        with open(prompt_file, encoding="utf-8") as f:
            data = yaml.safe_load(f)
        return data.get("system", "")
    return ""
