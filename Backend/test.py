import asyncio
from random import randint
from PIL import Image, UnidentifiedImageError
import requests
from dotenv import get_key
import os
from time import sleep
import io
import json
from tqdm import tqdm

# Function to open and display images based on given prompt
def open_images(prompt):
    folder_path = r"Data"
    prompt = prompt.replace(" ", "_")
    Files = [f"{prompt}{i}.jpg" for i in range(1, 5)]

    for jpg_file in Files:
        image_path = os.path.join(folder_path, jpg_file)

        try:
            img = Image.open(image_path)
            print(f"Opening image: {image_path}")
            img.show()
            sleep(1)
        except (IOError, UnidentifiedImageError):
            print(f"Unable to open image: {image_path}")

# API details
API_URL = "https://api-inference.huggingface.co/models/black-forest-labs/FLUX.1-dev"

headers = {"Authorization": f"Bearer {get_key('.env', 'HuggingFaceAPIKey')}"}

# Query the API safely
async def query(payload):
    response = await asyncio.to_thread(requests.post, API_URL, headers=headers, json=payload)

    content_type = response.headers.get("Content-Type", "")
    if "image" in content_type:
        return response.content
    else:
        print("API Error Response:", response.text)
        return None

# Generate and save images
async def generate_images(prompt: str):
    tasks = []

    for _ in tqdm(range(4), desc= "Submitting tasks"):
        payload = {
            "inputs": f"{prompt}, quality=4K, sharpness=maximum, Ultra High details, high resolution, seed={randint(0, 1000000)}",
        }
        task = asyncio.create_task(query(payload))
        tasks.append(task)

    # image_bytes_list = await asyncio.gather(*tasks)
    # Wait for all tasks to complete, and track progress
    image_bytes_list = []
    for coro in tqdm(asyncio.as_completed(tasks), total=len(tasks), desc="Receiving images"):
        result = await coro
        image_bytes_list.append(result)

    # Save the generated images in file
    for i, image_bytes in enumerate(image_bytes_list):
        if image_bytes:
            try:
                # Validate the image
                Image.open(io.BytesIO(image_bytes)).verify()
                with open(fr"Data\{prompt.replace(' ', '_')}{i+1}.jpg", "wb") as f:
                    f.write(image_bytes)
            except Exception as e:
                print(f"Image {i+1} is invalid or corrupt: {e}")
        else:
            print(f"Image {i+1} generation failed or no valid data received.")

# Wrapper to generate & open
def GenerateImages(prompt: str):
    asyncio.run(generate_images(prompt))
    open_images(prompt)

# Monitor file
while True:
    try:
        with open(r"Frontend\Files\ImageGeneration.data", "r") as f:
            Data: str = f.read()

        Prompt, Status = Data.split(",")

        if Status.strip() == "True":
            print("Generating Images ...")
            GenerateImages(prompt=Prompt.strip())

            with open(r"Frontend\Files\ImageGeneration.data", "w") as f:
                f.write("False,False")
            break
        else:
            sleep(1)
    except Exception as e:
        print("Error occurred:", e)
        sleep(1)
