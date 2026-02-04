"""Batch test script for verifying multiple images in a folder."""

import os
import sys
import base64
import requests
from pathlib import Path
from typing import List, Tuple
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed


# Configuration
API_URL = "http://36.7.84.146:23576/api/v1/verify"
TASK_NAME = "belt_foreign_object"  # Default task name
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
MAX_CONCURRENT = 3  # Maximum concurrent requests


def verify_image(image_path: Path, task_name: str) -> Tuple[str, bool, str, float, str]:
    """
    Verify a single image.

    Returns:
        Tuple of (image_name, match, reason, processing_time, error)
    """
    try:
        # Read and encode image
        with open(image_path, "rb") as f:
            image_b64 = base64.b64encode(f.read()).decode()

        # Prepare request
        data = {"image": image_b64, "task_name": task_name}

        # Call API
        start_time = datetime.now()
        response = requests.post(API_URL, json=data, timeout=60)
        elapsed = (datetime.now() - start_time).total_seconds()
        result = response.json()

        if response.status_code == 200:
            return (
                image_path.name,
                result.get("match", False),
                result.get("reason", ""),
                result.get("processing_time", elapsed),
                "",
            )
        else:
            return (
                image_path.name,
                False,
                "",
                elapsed,
                f"HTTP {response.status_code}: {result.get('detail', 'Unknown error')}",
            )

    except Exception as e:
        return (image_path.name, False, "", 0.0, str(e))


def batch_verify(image_folder: str, task_name: str):
    """Batch verify all images in a folder."""
    # Get all image files
    folder_path = Path(image_folder)
    if not folder_path.exists():
        print(f"❌ Folder not found: {image_folder}")
        return

    image_files = [
        f
        for f in folder_path.iterdir()
        if f.is_file() and f.suffix.lower() in IMAGE_EXTENSIONS
    ]

    if not image_files:
        print(f"❌ No image files found in: {image_folder}")
        return

    print(f"📁 Found {len(image_files)} images in: {image_folder}")
    print(f"🔍 Task: {task_name}")
    print(f"⚡ Max concurrent: {MAX_CONCURRENT}")
    print(f"🚀 Starting batch verification...\n")

    # Execute with thread pool
    start_time = datetime.now()
    results = []

    with ThreadPoolExecutor(max_workers=MAX_CONCURRENT) as executor:
        # Submit all tasks
        future_to_image = {
            executor.submit(verify_image, img_path, task_name): img_path
            for img_path in image_files
        }

        # Collect results as they complete
        for future in as_completed(future_to_image):
            results.append(future.result())

    total_time = (datetime.now() - start_time).total_seconds()

    # Analyze results
    success_count = 0
    match_true_count = 0
    match_false_count = 0
    error_count = 0

    print("\n" + "=" * 100)
    print(f"{'Image Name':<40} {'Match':<8} {'Time(s)':<10} {'Status':<10}")
    print("=" * 100)

    for img_name, match, reason, proc_time, error in results:
        if error:
            print(f"{img_name:<40} {'N/A':<8} {proc_time:<10.2f} ❌ Error")
            error_count += 1
        else:
            status = "✅ Pass" if match else "⏭️  Skip"
            print(f"{img_name:<40} {str(match):<8} {proc_time:<10.2f} {status}")
            success_count += 1
            if match:
                match_true_count += 1
            else:
                match_false_count += 1

    print("=" * 100)
    print(f"\n📊 Summary:")
    print(f"   Total images:      {len(image_files)}")
    print(f"   ✅ Success:         {success_count}")
    print(f"   ❌ Errors:          {error_count}")
    print(
        f"   🚨 Match=True:      {match_true_count} ({match_true_count/len(image_files)*100:.1f}%)"
    )
    print(
        f"   ⏭️  Match=False:     {match_false_count} ({match_false_count/len(image_files)*100:.1f}%)"
    )
    print(f"   ⏱️  Total time:      {total_time:.2f}s")
    print(f"   ⚡ Avg time/image:  {total_time/len(image_files):.2f}s")

    # Show details for errors if any
    if error_count > 0:
        print(f"\n❌ Error details:")
        for img_name, match, reason, proc_time, error in results:
            if error:
                print(f"   {img_name}: {error}")


def main():
    """Main entry point."""
    # Parse command line arguments
    if len(sys.argv) < 2:
        print("Usage: python batch_test.py <image_folder> [task_name]")
        print("\nAvailable task names:")
        print("  - personnel_fence: 人员围栏检测")
        print("  - belt_foreign_object: 皮带异物检测")
        print("  - crowd_detection: 人员拥挤检测")
        print("  - sleep_on_duty: 睡岗检测")
        print("  - safety_belt: 安全带检测")
        print("  - belt_deviation: 皮带跑偏检测")
        print(f"\nDefault task: {TASK_NAME}")
        sys.exit(1)

    image_folder = sys.argv[1]
    task_name = sys.argv[2] if len(sys.argv) > 2 else TASK_NAME

    # Run batch verification
    batch_verify(image_folder, task_name)


if __name__ == "__main__":
    main()
