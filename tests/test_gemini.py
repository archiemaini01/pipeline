import base64
import io
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import pytest
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src import services
from src.ai.base import ProviderError
from src.ai.gemini_provider import GeminiProvider
from src.storage import Store


TEST_KEY = "google-test-key"


def make_png(color: tuple[int, int, int]) -> bytes:
    buffer = io.BytesIO()
    Image.new("RGB", (24, 16), color).save(buffer, format="PNG")
    return buffer.getvalue()


def test_gemini_vision_uses_google_interactions_api():
    with patch("google.genai.Client") as client_factory:
        provider = GeminiProvider(api_key=TEST_KEY)
    provider.client = client_factory.return_value
    provider.client.interactions.create.return_value = SimpleNamespace(
        output_text='{"caption":"A red flower","tags":["flower"]}'
    )

    result = provider.vision_text("Describe this image", b"png-bytes")

    assert result == '{"caption":"A red flower","tags":["flower"]}'
    kwargs = provider.client.interactions.create.call_args.kwargs
    assert kwargs["model"] == "gemini-3.5-flash-lite"
    assert kwargs["input"][0] == {"type": "text", "text": "Describe this image"}
    assert kwargs["input"][1]["type"] == "image"
    assert kwargs["store"] is False


def test_gemini_image_edit_returns_only_real_image_bytes():
    image_bytes = b"generated-png"
    response = SimpleNamespace(
        output_image=SimpleNamespace(
            data=base64.b64encode(image_bytes).decode("ascii"),
        ),
        output_text=None,
    )
    with patch("google.genai.Client") as client_factory:
        provider = GeminiProvider(api_key=TEST_KEY)
    provider.client = client_factory.return_value
    provider.client.interactions.create.return_value = response

    result = provider.edit_image(b"source-png", "Make the flower blue")

    assert result == image_bytes
    kwargs = provider.client.interactions.create.call_args.kwargs
    assert kwargs["model"] == "gemini-nano-banana-3"
    assert kwargs["input"][0] == {"type": "text", "text": "Make the flower blue"}
    assert kwargs["store"] is False


def test_gemini_image_edit_fails_when_model_returns_no_image():
    response = SimpleNamespace(
        output_image=None,
        output_text="I cannot edit this.",
    )
    with patch("google.genai.Client") as client_factory:
        provider = GeminiProvider(api_key=TEST_KEY)
    provider.client = client_factory.return_value
    provider.client.interactions.create.return_value = response

    with pytest.raises(ProviderError, match="Gemini did not return an image"):
        provider.edit_image(b"source-png", "Make the flower blue")


def test_gemini_edit_workflow_stores_returned_image(tmp_path):
    source = make_png((40, 80, 120))
    edited = make_png((20, 180, 90))
    response = SimpleNamespace(
        output_image=SimpleNamespace(
            data=base64.b64encode(edited).decode("ascii"),
        ),
        output_text=None,
    )
    with patch("google.genai.Client") as client_factory:
        provider = GeminiProvider(api_key=TEST_KEY)
    provider.client = client_factory.return_value
    provider.client.interactions.create.return_value = response
    store = Store(tmp_path / "data")
    image = store.add_image(source, "source.png")

    version = services.apply_edit(
        store,
        provider,
        image.id,
        "Make the image green",
        refresh_caption=False,
        use_planner=False,
    )

    assert version.parent_id == image.original_version_id
    assert store.read_version_bytes(version) == edited


def test_gemini_errors_do_not_include_api_key():
    with patch("google.genai.Client") as client_factory:
        provider = GeminiProvider(api_key=TEST_KEY)
    provider.client = client_factory.return_value
    provider.client.interactions.create.side_effect = RuntimeError(
        f"request rejected for {TEST_KEY}"
    )

    with pytest.raises(ProviderError) as exc:
        provider.vision_text("Describe this image", b"png-bytes")

    assert TEST_KEY not in str(exc.value)
