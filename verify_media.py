import sqlite3
import urllib.request

def verify_media():
    conn = sqlite3.connect("avto_repair_shop.db")
    cursor = conn.cursor()
    
    tables = ["car_repairing", "car_repairman", "types_of_services"]
    all_ok = True
    
    for table in tables:
        print(f"Checking table: {table}")
        cursor.execute(f"SELECT image FROM {table}")
        rows = cursor.fetchall()
        for i, (url,) in enumerate(rows):
            if url.startswith("http"):
                try:
                    req = urllib.request.Request(url, method='HEAD')
                    with urllib.request.urlopen(req, timeout=5) as resp:
                        if resp.status == 200:
                            print(f"  [OK] Index {i}: {url[:50]}...")
                        else:
                            print(f"  [FAIL] Index {i}: {url[:50]}... (Status: {resp.status})")
                            all_ok = False
                except Exception as e:
                    # Some servers don't like HEAD, trying GET
                    try:
                        with urllib.request.urlopen(url, timeout=5) as resp:
                            if resp.status == 200:
                                print(f"  [OK] Index {i} (GET): {url[:50]}...")
                            else:
                                print(f"  [FAIL] Index {i}: {url[:50]}... (Status: {resp.status})")
                                all_ok = False
                    except Exception as e2:
                        print(f"  [ERROR] Index {i}: {url[:50]}... ({e2})")
                        all_ok = False
            elif url:
                if len(url) > 20: 
                    print(f"  [WARN] Index {i}: Detected likely file_id: {url[:20]}...")
                else:
                    print(f"  [FAIL] Index {i}: Invalid URL/ID: {url}")
                    all_ok = False
    
    conn.close()
    if all_ok:
        print("\nAll media URLs verified successfully (or detected as potential file_ids).")
    else:
        print("\nSome media URLs failed verification.")

if __name__ == "__main__":
    verify_media()
