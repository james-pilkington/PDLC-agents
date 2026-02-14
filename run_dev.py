import json
import re
from dev_agent import run_dev_build
from file_ops import load_db, save_db

def clean_json_output(text):
    """Extracts JSON from the Agent's text response."""
    try:
        # Try finding JSON between ```json ... ``` or just { ... }
        match = re.search(r"(\{.*\})", text, re.DOTALL)
        if match:
            return json.loads(match.group(1))
        return json.loads(text) # Try raw
    except:
        return None

def main():
    apps = load_db()
    if not apps:
        print("❌ No apps found.")
        return

    # For this test, we grab the first app
    # In production, you might loop through all apps
    target_app = apps[0] 
    
    print(f"🚀 Checking queue for: {target_app['name']}")
    
    # Run the Build (Returns a dict with output and feature_id)
    build_result = run_dev_build(target_app)
    
    if not build_result:
        print("✅ No pending features found. All done!")
        return

    print("🤖 Agent finished. Parsing results...")
    
    # Parse the Agent's JSON output
    agent_data = clean_json_output(build_result['agent_output'])
    
    if agent_data and 'netlify_site_id' in agent_data:
        # 1. Update App-Level Data (URL & ID)
        target_app['live_url'] = agent_data['deployed_url']
        target_app['netlify_site_id'] = agent_data['netlify_site_id']
        
        # 2. Update Feature Status
        built_feature_id = build_result['feature_built_id']
        for feature in target_app['features']:
            if feature['id'] == built_feature_id:
                feature['status'] = 'deployed'
                print(f"✅ Marked feature {built_feature_id} as DEPLOYED.")
        
        # 3. Save to DB
        save_db(apps)
        print(f"🎉 Database updated! Live URL: {target_app['live_url']}")
        
    else:
        print("❌ Error: Could not parse Agent output or deployment failed.")
        print("Raw Output:", build_result['agent_output'])

if __name__ == "__main__":
    main()