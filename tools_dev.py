import os
import requests
import zipfile
import shutil
import json
from crewai.tools import tool

@tool("Deploy to Netlify")
def deploy_to_netlify(site_id: str, build_folder: str):
    """
    Deploys a local folder to Netlify. 
    Returns a JSON string containing 'site_id' and 'url'.
    """
    token = os.getenv("NETLIFY_API_KEY")
    if not token:
        return json.dumps({"error": "NETLIFY_API_KEY missing"})

    # 1. Zip the folder
    if not os.path.exists(build_folder):
         return json.dumps({"error": f"Folder {build_folder} not found"})
         
    zip_filename = f"{build_folder}.zip"
    try:
        with zipfile.ZipFile(zip_filename, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for root, dirs, files in os.walk(build_folder):
                for file in files:
                    file_path = os.path.join(root, file)
                    arcname = os.path.relpath(file_path, start=build_folder)
                    zipf.write(file_path, arcname)
    except Exception as e:
        return json.dumps({"error": f"Zipping failed: {str(e)}"})

    # 2. Deploy
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/zip"
    }
    
    with open(zip_filename, 'rb') as f:
        data = f.read()

    url = "https://api.netlify.com/api/v1/sites"
    if site_id:
        url = f"https://api.netlify.com/api/v1/sites/{site_id}/deploys"
    
    response = requests.post(url, headers=headers, data=data)
    os.remove(zip_filename)

    if response.status_code in [200, 201]:
        res_json = response.json()
        # Handle difference between "New Site" and "New Deploy" response structure
        final_site_id = res_json.get('site_id') or res_json.get('id')
        final_url = res_json.get('ssl_url') or res_json.get('url')
        
        return json.dumps({
            "status": "success",
            "site_id": final_site_id,
            "url": final_url
        })
    else:
        return json.dumps({"error": f"Netlify Error: {response.text}"})