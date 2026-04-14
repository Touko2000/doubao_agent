from dotenv import load_dotenv
import os

BASE_URL = "https://ark.cn-beijing.volces.com/api/v3"
MODEL = "deepseek-v3-2-251201"

load_dotenv()
API_KEY = os.getenv("ARK_API_KEY")