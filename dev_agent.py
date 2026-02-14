import os
import json
from crewai import Agent, Task, Crew, Process
from crewai_tools import FileReadTool, FileWriterTool
from tools_dev import deploy_to_netlify
from dotenv import load_dotenv

load_dotenv()

read_tool = FileReadTool()
write_tool = FileWriterTool()

dev_agent = Agent(
    role='Senior Frontend Developer',
    goal='Build and Deploy web applications one feature at a time',
    backstory="""You are a precise developer. 
    You read requirements, write clean HTML/CSS/JS, and deploy immediately.
    You only work on ONE feature at a time to ensure quality.""",
    tools=[read_tool, write_tool, deploy_to_netlify],
    verbose=True,
    allow_delegation=False
)

coding_task = Task(
    description="""
    App Name: {app_name} (ID: {app_id})
    Existing Site ID: {site_id} (If empty, create new)
    
    CURRENT OBJECTIVE:
    Implement this ONE feature:
    {feature_json}
    
    INSTRUCTIONS:
    1. Read the existing code in ./builds/{app_id}/ (if any).
    2. Update 'index.html', 'style.css', and 'app.js' to implement the feature.
    3. Deploy using the 'Deploy to Netlify' tool.
    

    TECH STACK RULES:
    1. Single File: Everything must be in 'index.html' (or split into app.js if > 500 lines).
    2. Styling: USE TAILWIND CSS via CDN. Do not write a style.css file.
       - Header Example: <script src="https://cdn.tailwindcss.com"></script>
       - Usage: <button class="bg-blue-500 hover:bg-blue-700 text-white font-bold py-2 px-4 rounded">
    3. Icons: Use FontAwesome via CDN.
       - <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css">
    4. Logic: Use standard DOM manipulation.

    CRITICAL OUTPUT:
    Your Final Answer must be a STRICT JSON object:
    {{
        "deployed_url": "https://...",
        "netlify_site_id": "..."
    }}
    """,
    expected_output="JSON object with deployed_url and netlify_site_id",
    agent=dev_agent
)

def run_dev_build(app_data):
    # 1. Filter for pending features
    pending_features = [f for f in app_data['features'] if f.get('status') == 'pending']
    
    if not pending_features:
        return None  # No work to do
    
    # 2. TAKE ONLY THE FIRST ONE
    target_feature = pending_features[0]
    print(f"🔨 Building Single Feature: {target_feature['name']}")
    
    # 3. Define Site ID (pass empty string if it doesn't exist yet)
    current_site_id = app_data.get('netlify_site_id', '')
    
    crew = Crew(
        agents=[dev_agent],
        tasks=[coding_task],
        process=Process.sequential
    )
    
    result = crew.kickoff(inputs={
        'app_name': app_data['name'],
        'app_id': app_data['id'],
        'feature_json': json.dumps(target_feature),
        'site_id': current_site_id
    })
    
    # Return both the raw result AND the feature ID we just built
    return {
        "agent_output": str(result), 
        "feature_built_id": target_feature['id']
    }