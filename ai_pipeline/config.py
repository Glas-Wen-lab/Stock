"""Configuration for the local AI pipeline."""
import os

# Default to Qwen3:8b as discussed, or fallback to Hermes3
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:7b") # qwen3 is actually qwen2.5 in ollama currently
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")

# Path to the main application's SQLite database
DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "equity_intel.db")
