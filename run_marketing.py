from market_agent import run_marketing_campaign
from file_ops import load_db

def main():
    # 1. Load the database
    apps = load_db()
    if not apps:
        print("❌ No apps found.")
        return

    # 2. Select the first app (The one you just deployed)
    target_app = apps[0] 
    
    # 3. Inject a Fake URL if your previous dev run failed/didn't save
    # (Only needed if your json doesn't have a live_url yet)
    if 'live_url' not in target_app:
        target_app['live_url'] = "https://698bc4b00f2d15341829720d--dreamy-sable-3405db.netlify.app/"

    # 4. Run the Marketer
    result = run_marketing_campaign(target_app)
    
    print("\n-----------------------------")
    print("📢 MARKETER OUTPUT:")
    print(result)
    print("-----------------------------\n")

if __name__ == "__main__":
    main()