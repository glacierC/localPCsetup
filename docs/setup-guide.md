# Mac + Windows 4090 Local AI Image Generation Setup Guide

## Architecture Overview

```
+------------------+          LAN              +------------------------+
|   Mac (Client)   |  <----------------------> | Windows 4090 (Server)  |
|                  |       HTTP API/WebUI      |                        |
|  - Browser       |                           |  - Stable Diffusion    |
|  - Python API    |                           |  - ComfyUI (optional)  |
+------------------+                           +------------------------+
```

## Recommended: Stable Diffusion WebUI (AUTOMATIC1111)

Why this choice:
- One-click installation, beginner friendly
- Built-in Web UI for visual operation
- Built-in API for programmatic access
- Excellent RTX 4090 support
- Active community with abundant tutorials

---

## Step 1: Windows Server Installation

### 1.1 Install Stable Diffusion WebUI

1. **Download**
   - Visit: https://github.com/AUTOMATIC1111/stable-diffusion-webui
   - Download the entire project (Download ZIP or `git clone`)

2. **Installation Steps**
   ```
   1. Extract to an English path, e.g., D:\sd-webui
   2. Double-click webui-user.bat
   3. First run will auto-download dependencies (may need VPN)
   ```

### 1.2 Enable LAN Access (Critical!)

Edit `webui-user.bat`, find the `COMMANDLINE_ARGS=` line and change to:

```batch
set COMMANDLINE_ARGS=--listen --api --enable-insecure-extension-access
```

Parameters explained:
- `--listen`: Allow LAN devices to access (default is localhost only)
- `--api`: Enable API endpoints
- `--enable-insecure-extension-access`: Allow remote extension installation

### 1.3 Download Models

Recommended models (place in `models/Stable-diffusion/` directory):
- **SDXL 1.0**: Official high-quality model for general use
- **Realistic Vision**: Photorealistic portraits
- **DreamShaper**: Artistic styles

Download from: https://civitai.com (registration required)

### 1.4 Get Windows IP Address

Open Command Prompt on Windows and run:
```cmd
ipconfig
```
Find `IPv4 Address`, e.g., `192.168.1.100`

---

## Step 2: Mac Client Access

### 2.1 Web UI Access

Open browser on Mac and navigate to:
```
http://192.168.1.100:7860
```
(Replace IP with your actual Windows IP)

### 2.2 Python API Access

See the `scripts/` directory for Python client examples:
- `sd_client.py` - Main client library
- `example_txt2img.py` - Text-to-image example
- `example_img2img.py` - Image-to-image example

---

## Step 3: Windows Firewall Configuration

If Mac cannot connect, open Windows firewall port:

1. Open Windows Defender Firewall
2. Click "Advanced settings"
3. Inbound Rules -> New Rule
4. Select "Port" -> TCP -> Specific port: `7860`
5. Allow connection -> Finish

---

## Optional: ComfyUI (Advanced)

For more flexible workflow control, consider ComfyUI:

- Official: https://github.com/comfyanonymous/ComfyUI
- Advantages: Node-based workflow, more flexible and powerful
- Start command: `python main.py --listen 0.0.0.0 --port 8188`
- Mac access: `http://192.168.1.100:8188`

---

## Troubleshooting

### Q: Slow generation speed?
A: RTX 4090 should be fast (SDXL ~5-10 sec/image). Enable xformers acceleration:
```batch
set COMMANDLINE_ARGS=--listen --api --xformers
```

### Q: Out of VRAM?
A: Add parameter: `--medvram` or `--lowvram`

### Q: Cannot connect?
A: Check:
1. Windows firewall port 7860 is open
2. Both computers are on the same LAN
3. WebUI started with `--listen` parameter

---

## Verification Checklist

- [ ] Windows: Start WebUI, see `Running on local URL: http://0.0.0.0:7860`
- [ ] Windows: Local browser access `http://localhost:7860` works
- [ ] Mac: Browser access `http://<Windows-IP>:7860` works
- [ ] Mac: Run Python API script, image generated successfully
