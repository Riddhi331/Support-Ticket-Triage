"""All tunables in one place. Override with environment variables."""
import os

CATEGORIES = ["Billing", "Technical", "Account", "Shipping", "Other"]
PRIORITIES = ["Low", "Medium", "High", "Urgent"]

MODEL = os.getenv("TRIAGE_MODEL", "claude-haiku-5-5")
CONF_MIN = float(os.getenv("CONF_MIN", "0.75"))            # general confidence floor
CONF_MIN_HIGH = float(os.getenv("CONF_MIN_HIGH", "0.90"))  # stricter floor for High/Urgent

WORKERS = 8            # parallel LLM calls
MAX_RETRIES = 3        # attempts per ticket (exponential backoff + jitter)
TIMEOUT_S = 20         # per-call timeout
BREAKER_LIMIT = 8      # consecutive failures before we stop calling the LLM
MAX_CHARS = 3000       # text sent to the model (head + tail kept)
MIN_LETTERS = 12       # fewer letters than this = nothing to classify
