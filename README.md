# Vibe Demo

Local AI Image Generation System: Mac + Windows RTX 4090

## Overview

This project provides tools and documentation for setting up a local AI image generation system using:
- **Mac** as the client (browser or Python scripts)
- **Windows with RTX 4090** as the server running Stable Diffusion WebUI

## Quick Start

### 1. Server Setup (Windows)

See [docs/setup-guide.md](docs/setup-guide.md) for complete Windows setup instructions.

Key steps:
1. Install [Stable Diffusion WebUI](https://github.com/AUTOMATIC1111/stable-diffusion-webui)
2. Edit `webui-user.bat` to add: `--listen --api`
3. Download models from [Civitai](https://civitai.com)
4. Run `webui-user.bat`

### 2. Client Setup (Mac)

Install Python dependencies:
```bash
pip install -r requirements.txt
```

### 3. Generate Images

**Via Browser:**
```
http://<windows-ip>:7860
```

**Via Python:**
```python
from scripts.sd_client import text_to_image

image = text_to_image(
    prompt="a cute cat, photorealistic",
    host="192.168.1.100"
)
image.save("cat.png")
```

**Via CLI:**
```bash
cd scripts
python example_txt2img.py --host 192.168.1.100 --prompt "a sunset over mountains"
```

## Project Structure

```
vibe-demo/
├── docs/
│   └── setup-guide.md    # Complete Windows/Mac setup guide
├── scripts/
│   ├── sd_client.py      # Python client library
│   ├── example_txt2img.py  # Text-to-image example
│   └── example_img2img.py  # Image-to-image example
├── requirements.txt      # Python dependencies
└── README.md
```

## Configuration

Set environment variables or pass directly to functions:

| Variable | Default | Description |
|----------|---------|-------------|
| `SD_HOST` | 192.168.1.100 | Windows server IP |
| `SD_PORT` | 7860 | WebUI port |
| `SD_TIMEOUT` | 120 | Request timeout (seconds) |

## Documentation

- [Setup Guide](docs/setup-guide.md) - Complete installation instructions
