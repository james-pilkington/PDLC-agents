# file_ops.py
import json
import os

DB_FILE = "apps.json"

def load_db():
    if not os.path.exists(DB_FILE):
        return []
    with open(DB_FILE, 'r') as f:
        return json.load(f)

def save_db(data):
    with open(DB_FILE, 'w') as f:
        json.dump(data, f, indent=2)

def save_new_product(product_json):
    db = load_db()
    # Simple ID generation
    product_json['id'] = f"p_{len(db) + 1:03d}"
    db.append(product_json)
    save_db(db)
    print(f"✅ Saved new product: {product_json['name']}")

def update_product_features(product_id, new_features):
    db = load_db()
    for product in db:
        if product['id'] == product_id:
            # Assign IDs to new features
            existing_count = len(product.get('features', []))
            for i, feature in enumerate(new_features):
                feature['id'] = f"f_{existing_count + i + 1:03d}"
                feature['status'] = 'pending'
                product['features'].append(feature)
            save_db(db)
            print(f"✅ Added {len(new_features)} new features to {product['name']}")
            return