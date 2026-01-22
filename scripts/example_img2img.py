#!/usr/bin/env python3
"""
Image-to-Image Generation Example

This script demonstrates how to use the SD WebUI API to transform
existing images using AI.

Usage:
    python example_img2img.py --input photo.jpg --prompt "oil painting style"
    python example_img2img.py --input photo.jpg --prompt "anime style" --strength 0.8
"""

import argparse
import sys
from pathlib import Path

from sd_client import SDClient, SDConfig, Img2ImgParams


def main():
    parser = argparse.ArgumentParser(description="Transform images with AI")
    parser.add_argument(
        "--host",
        default="192.168.1.100",
        help="SD WebUI server host (default: 192.168.1.100)",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=7860,
        help="SD WebUI server port (default: 7860)",
    )
    parser.add_argument(
        "--input",
        required=True,
        help="Input image file path",
    )
    parser.add_argument(
        "--prompt",
        default="high quality, detailed, 8k",
        help="Text prompt for transformation",
    )
    parser.add_argument(
        "--negative",
        default="blurry, low quality, distorted",
        help="Negative prompt (things to avoid)",
    )
    parser.add_argument(
        "--strength",
        type=float,
        default=0.75,
        help="Denoising strength 0-1 (higher = more change, default: 0.75)",
    )
    parser.add_argument(
        "--steps",
        type=int,
        default=20,
        help="Number of inference steps (default: 20)",
    )
    parser.add_argument(
        "--output",
        default=None,
        help="Output file path (default: <input>_output.png)",
    )

    args = parser.parse_args()

    # Validate input file
    input_path = Path(args.input)
    if not input_path.exists():
        print(f"Error: Input file not found: {input_path}")
        sys.exit(1)

    # Set default output path
    if args.output is None:
        output_path = input_path.parent / f"{input_path.stem}_output.png"
    else:
        output_path = Path(args.output)

    # Create client
    config = SDConfig(host=args.host, port=args.port)
    client = SDClient(config)

    # Check connection
    print(f"Connecting to SD WebUI at {config.base_url}...")
    if not client.check_connection():
        print("Error: Cannot connect to SD WebUI server.")
        print("Make sure the server is running with --listen --api flags.")
        sys.exit(1)

    print("Connected successfully!")

    # Generate image
    params = Img2ImgParams(
        prompt=args.prompt,
        negative_prompt=args.negative,
        steps=args.steps,
        denoising_strength=args.strength,
    )

    print(f"\nTransforming image...")
    print(f"  Input: {input_path}")
    print(f"  Prompt: {args.prompt}")
    print(f"  Strength: {args.strength}")
    print(f"  Steps: {args.steps}")

    images = client.img2img(params, str(input_path))

    # Save output
    images[0].save(output_path)
    print(f"\nImage saved to: {output_path.absolute()}")


if __name__ == "__main__":
    main()
