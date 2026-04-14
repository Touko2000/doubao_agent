from dotenv import load_dotenv
import os

load_dotenv()


def _get_env_int(name, default):
    value = os.getenv(name)
    if value is None or value == "":
        return default
    try:
        return int(value)
    except ValueError:
        return default


def _get_env_bool(name, default):
    value = os.getenv(name)
    if value is None or value == "":
        return default
    return value.lower() in {"1", "true", "yes", "on"}


API_KEY = os.getenv("ARK_API_KEY")
BASE_URL = os.getenv("ARK_BASE_URL", "https://ark.cn-beijing.volces.com/api/v3")
MODEL = os.getenv("ARK_MODEL", "deepseek-v3-2-251201")
MAX_MEMORY_TURNS = _get_env_int("AGENT_MAX_MEMORY_TURNS", 10)
MAX_STEPS = _get_env_int("AGENT_MAX_STEPS", 8)
STREAM_OUTPUT = _get_env_bool("AGENT_STREAM_OUTPUT", True)