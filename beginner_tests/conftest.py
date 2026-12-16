
import os
import tempfile

import pytest
from fastapi.testclient import TestClient


# Use a fake API key for testing
os.environ["GEMINI_API_KEY"] = "test-key-not-real"

# Keep test databases and uploaded files
# outside the actual project
os.chdir(tempfile.mkdtemp(prefix="beginner-tests-"))

from app import main


@pytest.fixture
def client():
    return TestClient(main.app)
