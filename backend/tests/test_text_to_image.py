# backend/tests/test_text_to_image.py
import pytest
from pathlib import Path
from unittest.mock import MagicMock, patch
import shutil


def _make_fake_image(path: str) -> str:
    """Write a tiny black JPEG to simulate a Gradio-returned image path."""
    from PIL import Image
    img = Image.new("RGB", (64, 64), color=(0, 0, 0))
    img.save(path)
    return path


@pytest.mark.asyncio
async def test_generate_reference_image(tmp_path):
    """FLUX schnell is called with correct params; output is copied to output_path."""
    fake_result = str(tmp_path / "gradio_tmp.jpg")
    _make_fake_image(fake_result)

    with patch("pipeline.text_to_image._call_flux_schnell", return_value=fake_result):
        from pipeline.text_to_image import generate_reference_image

        output = str(tmp_path / "reference.jpg")
        result = await generate_reference_image(
            character_prompt="small brown rabbit, blue jacket",
            output_path=output,
            seed=42,
            width=1024,
            height=1024,
        )

    assert result == output
    assert Path(output).exists()


@pytest.mark.asyncio
async def test_generate_page_image_with_reference(tmp_path):
    """flux-IP-adapter is called when reference_path is provided."""
    fake_ref = str(tmp_path / "reference.jpg")
    _make_fake_image(fake_ref)

    fake_result = str(tmp_path / "gradio_page.jpg")
    _make_fake_image(fake_result)

    with patch("pipeline.text_to_image._call_flux_ip_adapter", return_value=fake_result):
        from pipeline.text_to_image import generate_page_image

        output = str(tmp_path / "page_01_original.jpg")
        result = await generate_page_image(
            reference_path=fake_ref,
            scene_prompt="rabbit running through a garden with flowers",
            output_path=output,
            seed=42,
            scale=0.75,
        )

    assert result == output
    assert Path(output).exists()


@pytest.mark.asyncio
async def test_generate_image_uses_ip_adapter_when_reference_exists(tmp_path):
    """generate_image() dispatches to IP-adapter when reference exists."""
    fake_ref = str(tmp_path / "reference.jpg")
    _make_fake_image(fake_ref)

    fake_result = str(tmp_path / "gradio_page.jpg")
    _make_fake_image(fake_result)

    with patch("pipeline.text_to_image._call_flux_ip_adapter", return_value=fake_result) as ip_mock, \
         patch("pipeline.text_to_image._call_flux_schnell") as schnell_mock:

        from pipeline.text_to_image import generate_image

        output = str(tmp_path / "page_01_original.jpg")
        await generate_image(
            scene_prompt="rabbit in a vegetable garden",
            output_path=output,
            reference_path=fake_ref,
            seed=42,
        )

    ip_mock.assert_called_once()
    schnell_mock.assert_not_called()


@pytest.mark.asyncio
async def test_generate_image_falls_back_to_schnell_without_reference(tmp_path):
    """generate_image() uses FLUX schnell when no reference_path is given."""
    fake_result = str(tmp_path / "gradio_schnell.jpg")
    _make_fake_image(fake_result)

    with patch("pipeline.text_to_image._call_flux_schnell", return_value=fake_result) as schnell_mock, \
         patch("pipeline.text_to_image._call_flux_ip_adapter") as ip_mock:

        from pipeline.text_to_image import generate_image

        output = str(tmp_path / "page_01_original.jpg")
        await generate_image(
            scene_prompt="rabbit in a garden",
            output_path=output,
            reference_path=None,
            seed=42,
        )

    schnell_mock.assert_called_once()
    ip_mock.assert_not_called()
