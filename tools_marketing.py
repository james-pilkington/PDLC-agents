import os
import requests
from crewai.tools import tool
from openai import OpenAI

# Initialize OpenAI Client (uses your existing .env key)
client = OpenAI()

@tool("Generate Promotional Image")
def generate_image(prompt: str, output_path: str):
    """
    Generates an image using DALL-E 3 based on a prompt.
    Saves the image to the specified output_path.
    """
    try:
        response = client.images.generate(
            model="dall-e-3",
            prompt=prompt,
            size="1024x1024",
            quality="standard",
            n=1,
        )

        image_url = response.data[0].url
        
        # Download the image
        img_data = requests.get(image_url).content
        
        # Ensure directory exists
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        with open(output_path, 'wb') as handler:
            handler.write(img_data)
            
        return f"Image successfully saved to {output_path}"
    
    except Exception as e:
        return f"Error generating image: {str(e)}"

@tool("Save Marketing Post")
def save_post(content: str, output_path: str):
    """
    Saves the text content (the LinkedIn post) to a markdown file.
    """
    try:
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, 'w') as f:
            f.write(content)
        return f"Post saved to {output_path}"
    except Exception as e:
        return f"Error saving post: {str(e)}"