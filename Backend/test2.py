from diffusers import StableDiffusionPipeline
import torch

pipe = StableDiffusionPipeline.from_pretrained("runwayml/stable-diffusion-v1-5", torch_dtype=torch.float16)
pipe = pipe.to("cuda")  # or "cpu"

prompt = "a futuristic city at sunset, ultra detailed"
image = pipe(prompt).images[0]
image.save("image1.png")