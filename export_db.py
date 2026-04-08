import sqlite3

def export_db():
    conn = sqlite3.connect("avto_repair_shop.db")
    cursor = conn.cursor()
    
    with open("db_export.txt", "w", encoding="utf-8") as f:
        cursor.execute("SELECT name, sql FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()
        for name, sql in tables:
            f.write(f"=== Table: {name} ===\n")
            f.write(f"{sql}\n\n")
            
            cursor.execute(f"SELECT * FROM {name}")
            rows = cursor.fetchall()
            for row in rows:
                f.write(f"{row}\n")
            f.write("\n" + "="*50 + "\n\n")
            
    conn.close()

if __name__ == "__main__":
    export_db()
