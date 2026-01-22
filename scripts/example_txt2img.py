#!/usr/bin/env python3
"""
Text-to-Image Generation Example

This script demonstrates how to use the SD WebUI API to generate
images from text prompts.

Usage:
    python example_txt2img.py
    python example_txt2img.py --host 192.168.1.100 --prompt "a sunset over mountains"
"""

import argparse
import sys
from pathlib import Path

from sd_client import SDClient, SDConfig, GenerationParams


def main():
    parser = argparse.ArgumentParser(description="Generate images from text prompts")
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
        "--prompt",
        default="a cute cat sitting on a couch, photorealistic, 8k, detailed fur",
        help="Text prompt for image generation",
    )
    parser.add_argument(
        "--negative",
        default="blurry, low quality, distorted",
        help="Negative prompt (things to avoid)",
    )
    parser.add_argument(
        "--steps",
        type=int,
        default=20,
        help="Number of inference steps (default: 20)",
    )
    parser.add_argument(
        "--width",
        type=int,
        default=1024,
        help="Image width (default: 1024)",
    )
    parser.add_argument(
        "--height",
        type=int,
        default=1024,
        help="Image height (default: 1024)",
    )
    parser.add_argument(
        "--output",
        default="output.png",
        help="Output file path (default: output.png)",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=-1,
        help="Random seed (-1 for random)",
    )

    args = parser.parse_args()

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

    # Show current model
    current_model = client.get_current_model()
    print(f"Current model: {current_model}")

    # Generate image
    params = GenerationParams(
        prompt=args.prompt,
        negative_prompt=args.negative,
        steps=args.steps,
        width=args.width,
        height=args.height,
        seed=args.seed,
    )

    print(f"\nGenerating image...")
    print(f"  Prompt: {args.prompt}")
    print(f"  Size: {args.width}x{args.height}")
    print(f"  Steps: {args.steps}")

    images = client.txt2img(params)

    # Save output
    output_path = Path(args.output)
    images[0].save(output_path)
    print(f"\nImage saved to: {output_path.absolute()}")


if __name__ == "__main__":
    main()
