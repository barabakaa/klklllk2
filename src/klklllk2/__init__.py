"""Privacy-first topic sentiment analysis for social-post exports."""

from .analysis import analyze_posts
from .accounts import load_account_database
from .ingest import read_posts
from .quality import validate_project_inputs
from .sentiment import score_text
from .topics import load_topics

__all__ = [
    "analyze_posts",
    "load_account_database",
    "load_topics",
    "read_posts",
    "score_text",
    "validate_project_inputs",
]
__version__ = "0.1.0"
