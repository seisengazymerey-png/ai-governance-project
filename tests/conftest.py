import os
import sys

# Make "app" importable and force mock AI mode in tests
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
os.environ.pop("OPENAI_API_KEY", None)
