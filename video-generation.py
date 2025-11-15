import os
import time
import sys
from google import genai
from google.genai import types

# Configuration constants
VEO_MODEL_ID = "veo-3.1-generate-preview"
OUTPUT_DIR = "generated_videos"


def generate_and_save_veo_video(prompt: str, output_path: str):
    """
    Generates a video using the Veo model, polls the operation status,
    downloads the resulting video, and saves it to the specified local path.
    """
    # 1. Check API Key
    api_key = "GEMINI_API_KEY"
    if not api_key:
        print("Error: GEMINI_API_KEY environment variable not set.")
        sys.exit(1)

    try:
        # 2. Initialize the client
        client = genai.Client(api_key=api_key)

        # 3. Create output directory
        os.makedirs(os.path.dirname(output_path), exist_ok=True)

        print(f"--- Starting Video Generation ---")
        print(f"Prompt: {prompt}")

        # 4. Start the long-running video generation operation
        # Note: Veo generation is an asynchronous, long-running process.
        operation = client.models.generate_videos(
            model=VEO_MODEL_ID,
            prompt=prompt,
            config=types.GenerateVideosConfig(
                aspect_ratio="16:9",
                resolution="720p",  # Use 720p for faster generation times
                duration_seconds=8,
                number_of_videos=1,
            ),
        )

        # 5. Poll the operation status until the video is ready
        print("\nWaiting for video generation to complete...")
        while not operation.done:
            # Polling delay can be adjusted; video generation takes time (often minutes)
            time.sleep(15)
            # Re-fetch the operation status
            operation = client.operations.get(operation)
            print("Status: Video still generating...")

        # 6. Process the result
        if operation.error:
            print(f"\n--- ERROR ---")
            print(f"Video generation failed with error: {operation.error}")
            return

        # 7. Download and Save the video file
        generated_video = operation.result.generated_videos[0]

        # The 'download' step fetches the file data using the File API
        client.files.download(file=generated_video.video)

        # The 'save' step writes the downloaded file content to the local disk
        generated_video.video.save(output_path)

        print(f"\n--- SUCCESS ---")
        print(f"Video generation completed.")
        print(f"File saved locally to: {output_path}")

    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        print("Ensure you have a valid API key with billing enabled for Veo models.")


if __name__ == "__main__":
    # --- Example Usage ---

    # Customize your prompt
    VIDEO_PROMPT = "A majestic space whale swimming through a nebula, detailed 3D art, smooth camera movement."

    # Define the output file name, including the current timestamp to avoid overwriting
    timestamp = time.strftime("%Y%m%d_%H%M%S")
    output_filename = os.path.join(OUTPUT_DIR, f"veo_video_{timestamp}.mp4")

    generate_and_save_veo_video(
        prompt=VIDEO_PROMPT,
        output_path=output_filename
    )
