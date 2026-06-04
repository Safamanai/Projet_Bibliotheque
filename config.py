import os

SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key-change-in-prod")
DEBUG = os.environ.get("DEBUG", "true").lower() == "true"
PORT = int(os.environ.get("PORT", 5000))

# Clé Anthropic pour le chatbot
ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY", "")

DB_CONFIG = {
    "host":     os.environ.get("DB_HOST", "localhost"),
    "user":     os.environ.get("DB_USER", "root"),
    "password": os.environ.get("DB_PASSWORD", ""),
    "database": os.environ.get("DB_NAME", "bibliotheque"),
}
