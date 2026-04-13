from dotenv import load_dotenv
import os

load_dotenv()

ANTHROPIC_API_KEY: str = os.environ["ANTHROPIC_API_KEY"]
MODEL_NAME: str = os.getenv("MODEL_NAME", "claude-3-5-haiku-latest")
CHUNK_SIZE: int = int(os.getenv("CHUNK_SIZE", "5"))
