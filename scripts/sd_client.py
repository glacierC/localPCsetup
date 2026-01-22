"""
Stable Diffusion WebUI API Client

A Python client for interacting with the AUTOMATIC1111 Stable Diffusion WebUI API.
Designed for Mac clients connecting to a Windows server with RTX 4090.
"""

import base64
import io
import os
from dataclasses import dataclass, field
from typing import Optional

import requests
from PIL import Image


@dataclass
class SDConfig:
    """Configuration for SD WebUI connection."""

    host: str = "192.168.1.100"
    port: int = 7860
    timeout: int = 120

    @property
    def base_url(self) -> str:
        return f"http://{self.host}:{self.port}"

    @classmethod
    def from_env(cls) -> "SDConfig":
        """Create config from environment variables."""
        return cls(
            host=os.getenv("SD_HOST", "192.168.1.100"),
            port=int(os.getenv("SD_PORT", "7860")),
            timeout=int(os.getenv("SD_TIMEOUT", "120")),
        )


@dataclass
class GenerationParams:
    """Parameters for image generation."""

    prompt: str
    negative_prompt: str = ""
    steps: int = 20
    width: int = 1024
    height: int = 1024
    cfg_scale: float = 7.0
    sampler_name: str = "DPM++ 2M Karras"
    seed: int = -1
    batch_size: int = 1

    def to_payload(self) -> dict:
        return {
            "prompt": self.prompt,
            "negative_prompt": self.negative_prompt,
            "steps": self.steps,
            "width": self.width,
            "height": self.height,
            "cfg_scale": self.cfg_scale,
            "sampler_name": self.sampler_name,
            "seed": self.seed,
            "batch_size": self.batch_size,
        }


@dataclass
class Img2ImgParams(GenerationParams):
    """Parameters for image-to-image generation."""

    denoising_strength: float = 0.75
    resize_mode: int = 0

    def to_payload(self) -> dict:
        payload = super().to_payload()
        payload["denoising_strength"] = self.denoising_strength
        payload["resize_mode"] = self.resize_mode
        return payload


class SDClient:
    """Client for Stable Diffusion WebUI API."""

    def __init__(self, config: Optional[SDConfig] = None):
        self.config = config or SDConfig.from_env()

    def _request(self, endpoint: str, payload: dict) -> dict:
        """Make a POST request to the API."""
        url = f"{self.config.base_url}{endpoint}"
        response = requests.post(url, json=payload, timeout=self.config.timeout)
        response.raise_for_status()
        return response.json()

    def _get(self, endpoint: str) -> dict:
        """Make a GET request to the API."""
        url = f"{self.config.base_url}{endpoint}"
        response = requests.get(url, timeout=self.config.timeout)
        response.raise_for_status()
        return response.json()

    def _decode_image(self, base64_str: str) -> Image.Image:
        """Decode base64 string to PIL Image."""
        image_data = base64.b64decode(base64_str)
        return Image.open(io.BytesIO(image_data))

    def _encode_image(self, image: Image.Image, format: str = "PNG") -> str:
        """Encode PIL Image to base64 string."""
        buffer = io.BytesIO()
        image.save(buffer, format=format)
        return base64.b64encode(buffer.getvalue()).decode()

    def _load_image_file(self, path: str) -> str:
        """Load image file and encode to base64."""
        with open(path, "rb") as f:
            return base64.b64encode(f.read()).decode()

    def check_connection(self) -> bool:
        """Check if the SD WebUI server is reachable."""
        try:
            self._get("/sdapi/v1/sd-models")
            return True
        except requests.RequestException:
            return False

    def get_models(self) -> list[dict]:
        """Get list of available models."""
        return self._get("/sdapi/v1/sd-models")

    def get_samplers(self) -> list[dict]:
        """Get list of available samplers."""
        return self._get("/sdapi/v1/samplers")

    def get_current_model(self) -> str:
        """Get the currently loaded model."""
        options = self._get("/sdapi/v1/options")
        return options.get("sd_model_checkpoint", "")

    def set_model(self, model_name: str) -> None:
        """Set the model to use for generation."""
        payload = {"sd_model_checkpoint": model_name}
        url = f"{self.config.base_url}/sdapi/v1/options"
        response = requests.post(url, json=payload, timeout=self.config.timeout)
        response.raise_for_status()

    def txt2img(self, params: GenerationParams) -> list[Image.Image]:
        """
        Generate images from text prompt.

        Args:
            params: Generation parameters

        Returns:
            List of generated PIL Images
        """
        result = self._request("/sdapi/v1/txt2img", params.to_payload())
        return [self._decode_image(img) for img in result["images"]]

    def img2img(
        self,
        params: Img2ImgParams,
        init_image: Image.Image | str,
    ) -> list[Image.Image]:
        """
        Generate images from an initial image.

        Args:
            params: Generation parameters
            init_image: PIL Image or path to image file

        Returns:
            List of generated PIL Images
        """
        if isinstance(init_image, str):
            init_base64 = self._load_image_file(init_image)
        else:
            init_base64 = self._encode_image(init_image)

        payload = params.to_payload()
        payload["init_images"] = [init_base64]

        result = self._request("/sdapi/v1/img2img", payload)
        return [self._decode_image(img) for img in result["images"]]

    def interrogate(self, image: Image.Image | str, model: str = "clip") -> str:
        """
        Interrogate an image to get a text description.

        Args:
            image: PIL Image or path to image file
            model: Interrogation model ('clip' or 'deepdanbooru')

        Returns:
            Text description of the image
        """
        if isinstance(image, str):
            image_base64 = self._load_image_file(image)
        else:
            image_base64 = self._encode_image(image)

        payload = {"image": image_base64, "model": model}
        result = self._request("/sdapi/v1/interrogate", payload)
        return result.get("caption", "")

    def get_progress(self) -> dict:
        """Get current generation progress."""
        return self._get("/sdapi/v1/progress")

    def interrupt(self) -> None:
        """Interrupt current generation."""
        url = f"{self.config.base_url}/sdapi/v1/interrupt"
        requests.post(url, timeout=self.config.timeout)


def text_to_image(
    prompt: str,
    negative_prompt: str = "",
    steps: int = 20,
    width: int = 1024,
    height: int = 1024,
    host: str = "192.168.1.100",
    port: int = 7860,
) -> Image.Image:
    """
    Simple function to generate an image from text.

    Args:
        prompt: Text description of the image to generate
        negative_prompt: Things to avoid in the image
        steps: Number of inference steps
        width: Image width
        height: Image height
        host: SD WebUI server host
        port: SD WebUI server port

    Returns:
        Generated PIL Image
    """
    config = SDConfig(host=host, port=port)
    client = SDClient(config)
    params = GenerationParams(
        prompt=prompt,
        negative_prompt=negative_prompt,
        steps=steps,
        width=width,
        height=height,
    )
    images = client.txt2img(params)
    return images[0]


def image_to_image(
    init_image: Image.Image | str,
    prompt: str,
    denoising_strength: float = 0.75,
    steps: int = 20,
    host: str = "192.168.1.100",
    port: int = 7860,
) -> Image.Image:
    """
    Simple function to transform an image based on a prompt.

    Args:
        init_image: Initial image (PIL Image or file path)
        prompt: Text description for transformation
        denoising_strength: How much to change (0-1)
        steps: Number of inference steps
        host: SD WebUI server host
        port: SD WebUI server port

    Returns:
        Generated PIL Image
    """
    config = SDConfig(host=host, port=port)
    client = SDClient(config)
    params = Img2ImgParams(
        prompt=prompt,
        denoising_strength=denoising_strength,
        steps=steps,
    )
    images = client.img2img(params, init_image)
    return images[0]
