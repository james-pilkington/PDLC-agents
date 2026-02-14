import os
from crewai import Agent, Task, Crew, Process
from crewai_tools import SerperDevTool
from dotenv import load_dotenv

# 1. Load your API keys
load_dotenv()

# 2. Give the Agent a Tool (The ability to Google Search)
search_tool = SerperDevTool()

# 3. Define the Agent (The "Persona")
pm_agent = Agent(
    role='Product Manager',
    goal='Manage product requirements',
    backstory="""You are an expert PM. You are decisive and technical.
    You can create new products OR add features to existing ones.
    Your output is always strict JSON that a developer can use immediately.""",
    tools=[search_tool],
    verbose=True,
    allow_delegation=False
)

# -------------------------------------------------------------------
# TASK 1: CREATE NEW PRODUCT
# -------------------------------------------------------------------
create_product_task = Task(
    description="""
    1. Research trends for: {user_input}
    2. Select ONE idea that solves a specific pain point.
    3. Draft a specific Product Requirements Document (PRD).
    
    CRITICAL INSTRUCTIONS:
    - Focus on BEHAVIOR, not implementation.
    - Write "User Stories" that follow the format: "As a [role], I want [feature], so that [benefit]".
    - Write "Acceptance Criteria" for each story.
    - Define "Technical Constraints".
    
    CRITICAL CONSTRAINTS (DO NOT IGNORE):
    1. The product MUST be a Web Application (HTML/JS/CSS). 
    2. DO NOT suggest "Mobile Apps", "iOS", or "Android".
    3. DO NOT suggest complex backends. Use "LocalStorage" or simple APIs.
    4. The scope must be buildable in 24 hours.
    """,
    expected_output="""
    A valid JSON object (NO markdown formatting) with this structure:
    {
        "name": "String",
        "vision": "String",
        "target_audience": "String",
        "technical_constraints": [
            "Constraint 1", "Constraint 2"
        ],
        "styling": {
            "theme": "Dark/Light",
            "primary_color": "Hex Code",
            "font": "Font Name"
        },
        "features": [
            {
                "name": "Feature Name",
                "user_story": "As a user...",
                "acceptance_criteria": [
                    "Criteria 1", "Criteria 2"
                ]
            }
        ]
    }
    """,
    agent=pm_agent
)

# -------------------------------------------------------------------
# TASK 2: UPDATE EXISTING PRODUCT
# -------------------------------------------------------------------
update_product_task = Task(
    description="""
    Here is the current product state: 
    {current_product_json}
    
    The user wants to: {user_input}
    
    1. Analyze the existing features.
    2. Define NEW features that satisfy the user request.
    3. Ensure they don't conflict with existing features.
    """,
    expected_output="""
    A valid JSON List of ONLY the NEW features. Format:
    [
        {
            "name": "New Feature Name",
            "user_story": "As a user...",
            "acceptance_criteria": ["Criteria 1", "Criteria 2"]
        }
    ]
    """,
    agent=pm_agent
)

# -------------------------------------------------------------------
# HELPER FUNCTIONS (The "Interface")
# -------------------------------------------------------------------

def run_pm_create(idea):
    """
    Called by main.py when user wants a NEW product.
    """
    crew = Crew(
        agents=[pm_agent],
        tasks=[create_product_task],
        process=Process.sequential
    )
    # kickoff returns a 'CrewOutput' object. We want the string.
    result = crew.kickoff(inputs={'user_input': idea})
    return str(result)

def run_pm_update(current_product, user_request):
    """
    Called by main.py when user wants to UPDATE an existing product.
    """
    crew = Crew(
        agents=[pm_agent],
        tasks=[update_product_task],
        process=Process.sequential
    )
    # We pass the whole existing JSON so the PM knows the context
    result = crew.kickoff(inputs={
        'current_product_json': str(current_product),
        'user_input': user_request
    })
    return str(result)

# Optional: Keep this for testing independently (run 'python3 pm_agent.py')
if __name__ == "__main__":
    print("### Testing PM Agent in Isolation ###")
    test_input = "A simple habit tracker"
    print(run_pm_create(test_input))