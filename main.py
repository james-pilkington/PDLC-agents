import inquirer
from file_ops import load_db, save_new_product, update_product_features
from pm_agent import run_pm_create, run_pm_update
import json
import re

# --- THE FIX: A CLEANING FUNCTION ---
def clean_text(text):
    """
    Strips 'Final Answer:', markdown code blocks, and handles both
    JSON Objects {} and JSON Arrays [].
    """
    # 1. Remove "Final Answer:" prefix if present
    text = re.sub(r'(?i)final answer:\s*', '', text)
    
    # 2. Extract content between ```json and ``` if present
    match = re.search(r"```json\s*(.*?)```", text, re.DOTALL)
    if match:
        return match.group(1).strip()
    
    # 3. Extract content between ``` and ``` (sometimes agent forgets 'json')
    match = re.search(r"```\s*(.*?)```", text, re.DOTALL)
    if match:
        return match.group(1).strip()

    # 4. Extract content between [ and ] (FOR ARRAYS/LISTS - The fix for your error)
    # We look for the first '[' and the last ']'
    match = re.search(r"(\[.*\])", text, re.DOTALL)
    if match:
        return match.group(1).strip()

    # 5. Extract content between { and } (FOR OBJECTS)
    match = re.search(r"(\{.*\})", text, re.DOTALL)
    if match:
        return match.group(1).strip()
        
    return text.strip()

def main():
    apps = load_db()
    
    questions = [
        inquirer.List('action',
            message="What do you want to do?",
            choices=['Create New Product', 'Update Existing Product'],
        ),
    ]
    answer = inquirer.prompt(questions)

    if answer['action'] == 'Create New Product':
        idea = input("Enter your high-level idea: ")
        print("🚀 Spinning up PM Agent to create new product...")
        
        raw_result = run_pm_create(idea)
        cleaned_result = clean_text(raw_result)
        
        try:
            result_json = json.loads(cleaned_result)
            save_new_product(result_json)
        except json.JSONDecodeError as e:
            print(f"❌ JSON Parse Error: {e}")
            print(f"Debug - Raw output: {raw_result}")

    elif answer['action'] == 'Update Existing Product':
        if not apps:
            print("No apps found! Create one first.")
            return

        app_choices = [f"{app['id']}: {app['name']}" for app in apps]
        app_q = [inquirer.List('app', message="Select App", choices=app_choices)]
        app_ans = inquirer.prompt(app_q)
        
        selected_id = app_ans['app'].split(':')[0]
        selected_app = next(a for a in apps if a['id'] == selected_id)
        
        request = input(f"What features do you want to add to {selected_app['name']}? ")
        print("🚀 Spinning up PM Agent to add features...")
        
        raw_result = run_pm_update(selected_app, request)
        cleaned_result = clean_text(raw_result)
        
        try:
            new_features = json.loads(cleaned_result)
            update_product_features(selected_id, new_features)
        except json.JSONDecodeError as e:
            print(f"❌ JSON Parse Error: {e}")
            print(f"Debug - Raw output: {raw_result}")

if __name__ == "__main__":
    main()