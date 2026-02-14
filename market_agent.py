import os
from crewai import Agent, Task, Crew, Process
from tools_marketing import generate_image, save_post
from dotenv import load_dotenv

load_dotenv()

# 1. Define the Agent
marketer_agent = Agent(
    role='Product Marketing Manager',
    goal='Create viral LinkedIn content for new product launches',
    backstory="""You are a top-tier Tech Influencer and PMM. 
    You know how to write "hooks" that stop the scroll.
    You ignore technical jargon and focus on "Value" and "Pain Points".
    You also have an eye for design and can describe compelling visuals.""",
    tools=[generate_image, save_post],
    verbose=True,
    allow_delegation=False
)

# 2. Define the Task
marketing_task = Task(
    description="""
    The Product "{app_name}" has just launched new features!
    
    Here is the App Info:
    - Vision: {app_vision}
    - New Features: {features}
    - Live URL: {app_url}
    
    YOUR JOB:
    1. Write a LinkedIn Post.
       - Style: Viral, punchy, short paragraphs.
       - Structure: Hook -> Pain Point -> Solution ({app_name}) -> Call to Action (Link).
    
    2. Design an Image Prompt.
       - Create a prompt for DALL-E 3 that visualizes the "Benefit" of the app.
       - Style: "Minimalist 3D render, high quality, tech aesthetic, {primary_color} tones".
    
    3. EXECUTE:
       - Use the 'Generate Promotional Image' tool to create the image. Save it to: ./marketing/{app_id}/launch_image.png
       - Use the 'Save Marketing Post' tool to save the text. Save it to: ./marketing/{app_id}/linkedin_post.md
    """,
    expected_output="A confirmation that the post and image were saved locally.",
    agent=marketer_agent
)

def run_marketing_campaign(app_data):
    # Only market if there is a URL
    if 'netlify_site_id' not in app_data and 'status' != 'live':
        return "Error: App is not live yet. Cannot market."
    
    # Get the URL (fallback to a placeholder if testing without deploy)
    live_url = app_data.get('live_url', 'https://placeholder-url.com')
    
    print(f"📢 Starting Marketing Campaign for {app_data['name']}...")
    
    crew = Crew(
        agents=[marketer_agent],
        tasks=[marketing_task],
        process=Process.sequential
    )
    
    result = crew.kickoff(inputs={
        'app_name': app_data['name'],
        'app_id': app_data['id'],
        'app_vision': app_data['vision'],
        'features': str([f['name'] for f in app_data['features']]), # Just pass names to keep it simple
        'app_url': live_url,
        'primary_color': app_data['styling']['primary_color']
    })
    
    return str(result)