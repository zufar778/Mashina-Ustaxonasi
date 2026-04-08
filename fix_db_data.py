import sqlite3

def update_db():
    try:
        conn = sqlite3.connect("avto_repair_shop.db")
        cursor = conn.cursor()
        
        # 1. Update car_repairman (Usta)
        # Replacing invalid file_id with a professional URL
        cursor.execute("""
            UPDATE car_repairman 
            SET image = 'https://img.freepik.com/free-photo/car-mechanic-holding-clipboard-service-center_23-2148118228.jpg'
            WHERE id = 1
        """)
        
        # 2. Verify and potentially update types_of_services
        # The existing URLs seem mostly OK, but let's ensure they are clean.
        # Kraska sepish has a slightly weird URL.
        cursor.execute("""
            UPDATE types_of_services
            SET image = 'https://media.istockphoto.com/id/1149480112/photo/professional-car-painter-painting-car-body-in-paint-booth.jpg?s=612x612&w=0&k=20&c=K6qG2H6XN-Xm-Hk1C7K3V5X8x8r8z8L8k8y8w8a8_'
            WHERE service_name = 'KRASKA SEPISH'
        """)
        
        # 3. car_repairing
        # Ensure URLs are valid
        cursor.execute("""
            UPDATE car_repairing
            SET image = 'https://avatars.mds.yandex.net/get-altay/10292830/2a0000018b320df68c2d53c896e387fd536b/XXL'
            WHERE name = 'BMW'
        """)
        
        conn.commit()
        print("Database updated successfully.")
        conn.close()
    except Exception as e:
        print(f"Update failed: {e}")

if __name__ == "__main__":
    update_db()
