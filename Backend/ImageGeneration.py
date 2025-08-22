import asyncio
from random import randint
from PIL import Image
import requests
from dotenv import get_key
import os
from time import sleep
from tqdm import tqdm # for progress bar
import io

# Function to open and display images based on given prompt
def open_images(prompt):
    folder_path = r"Data" # Folder where the images are stored.
    prompt = prompt.replace(" ","_") # Replace spaces in the prompt with underscores.

    # Generate the filenames for images
    Files = [f"{prompt}{i}.jpg" for i in range(1,5)]

    for jpg_file in Files:
        image_path = os.path.join(folder_path,jpg_file)

        try:
            # Try to open and display image
            img = Image.open(image_path)
            print(f"Opening image: {image_path}")
            img.show()
            sleep(1) # Wait for 1 second before opening the next image
        
        except IOError:
            print(f"Unable to open image: {image_path}")

# API details for the Hugging Face Stable Diffusion model
API_URL = "https://api-inference.huggingface.co/models/black-forest-labs/FLUX.1-dev"
headers = {"Authorization": f"Bearer {get_key('.env', 'HuggingFaceAPIKey')}"}

# Async function to send a query to Hugging face API
async def query(payload):
    response = await asyncio.to_thread(requests.post, API_URL, headers=headers, json=payload)
    return response.content

# Async function to generate images based on prompt
async def generate_images(prompt:str):
    tasks = []

    # Create 4 generation tasks
    print("Submitting generation tasks...")
    for _ in tqdm(range(4), desc="Submitting"):
        payload = {
            "inputs": f"{prompt}, quality=4K, sharpness=maximum, Ultra High details, high resolution, seed={randint(0, 1000000)}",
        }
        task = asyncio.create_task(query(payload))
        tasks.append(task)

    # Wait for all tasks to complete, and track progress
    print("Waiting for image responses...")
    image_bytes_list = []
    for coro in tqdm(asyncio.as_completed(tasks), total=4, desc="Generating"):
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
    
    # Old code Kaushik Shresth
    # # Create 4 image generation tasks
    # for _ in range(4):
    #     payload = {
    #         "inputs": f"{prompt}, quality=4K, sharpness=maximum, Ultra High details, high resolution, seed = {randint(0, 1000000)}",
    #     }
    #     task = asyncio.create_task(query(payload))
    #     tasks.append(task)

    # # Wait for all tasks to complete
    # image_bytes_list = await asyncio.gather(*tasks)

    # # Save the generated images to files
    # for i, image_bytes in enumerate(image_bytes_list):
    #     with open(fr"Data\{prompt.replace(' ','_')}{i+1}.jpg","wb") as f:
    #         f.write(image_bytes)
    
# Wrapper function to generate and open images
def GenerateImages(prompt:str):
    asyncio.run(generate_images(prompt)) # run the generate_images function asynchronously
    open_images(prompt) # open the generated images

# Main loop to montior image generation process
while True:

    try:
        # Read the status and prompt data file
        with open(r"Frontend\Files\ImageGeneration.data","r") as f:
            Data: str = f.read()

        Prompt, Status = Data.split(",")

        # If the status indicates image generation request
        if Status == "True":
            print("Generating Images ... ")
            ImageStatus = GenerateImages(prompt=Prompt)

            # Reset the status in file after generating image
            with open(r"Frontend\Files\ImageGeneration.data","w") as f:
                f.write("False,False")
                break # exit loop

        else:
            sleep(1) # Wait for 1 second before checking again
    
    except Exception as e:
        print("Error occurred:", e)
        sleep(1)
    # Old code
    # except:
    #     pass