import sqlite3

def check_db():
    try:
        conn = sqlite3.connect("avto_repair_shop.db")
        cursor = conn.cursor()
        
        tables = ["car_repairing", "car_repairman", "types_of_services"]
        for table in tables:
            print(f"--- {table} ---")
            cursor.execute(f"SELECT * FROM {table}")
            rows = cursor.fetchall()
            for row in rows:
                print(f"Row: {row}")
                # Assuming index 2 is usually the photo URL/ID
                if len(row) > 2:
                    photo = row[2]
                    print(f"  Photo (length {len(str(photo))}): '{photo}'")
            print("-" * 20)
            
        conn.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    check_db()
