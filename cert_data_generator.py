#!/usr/bin/env python3
"""
CMU CERT Dataset (v6) Synthetic Data Generator
==================================================
This script generates synthetic insider threat data that mimics the structure
and characteristics of the CMU CERT Dataset version 6.

The generated dataset includes:
- Login/Logout activities
- File access logs
- Email activities
- Device usage (USB)
- Web browsing history
- HTTP requests
"""

import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta
import os
from faker import Faker
import json

# Initialize Faker for realistic data generation
fake = Faker()

class CERTDataGenerator:
    def __init__(self, num_users, num_days, base_date):
        self.num_users = num_users
        self.num_days = num_days
        # Convert string date to datetime object
        if isinstance(base_date, str):
            self.base_date = datetime.strptime(base_date, "%Y-%m-%d")
        else:
            self.base_date = base_date
        
        self.departments = [
            "Engineering", "Finance", "HR", "Marketing", "Sales", 
            "IT", "Operations", "Legal", "Research", "Customer Service"
        ]

        self.roles = [
            "Manager", "Senior Developer", "Developer", "Analyst", 
            "Administrator", "Specialist", "Coordinator", "Director",
            "Team Lead", "Consultant", "Associate", "Intern"
        ]

        self.locations = ["Office", "Remote", "Hybrid"]
        
        # Generate user profiles
        self.users = self._generate_users()
        self.domains = ["dtaa.com", "dtaa.org"]
        
        # Malicious users (insider threats) - 2-5% of users
        self.malicious_users = random.sample(list(self.users.keys()), 
                                           max(1, int(0.03 * num_users)))
        
        # File categories and extensions
        self.file_categories = {
            "Documents": [".doc", ".docx", ".pdf", ".txt", ".rtf"],
            "Spreadsheets": [".xls", ".xlsx", ".csv"],
            "Images": [".jpg", ".png", ".gif", ".bmp"],
            "Code": [".py", ".java", ".cpp", ".js", ".html"],
            "Confidential": [".pdf", ".doc", ".xls"]
        }
        
        # Websites categories
        self.websites = {
            "work_related": ["github.com", "stackoverflow.com", "docs.google.com", "microsoft.com"],
            "social": ["facebook.com", "twitter.com", "linkedin.com", "instagram.com"],
            "job_sites": ["indeed.com", "linkedin.com/jobs", "monster.com", "glassdoor.com"],
            "suspicious": ["pastebin.com", "mega.nz", "dropbox.com", "wetransfer.com"],
            "news": ["cnn.com", "bbc.com", "reuters.com", "techcrunch.com"]
        }

    def _generate_users(self):
        """Generate user profiles with realistic information"""
        users = {}
        for i in range(self.num_users):
            user_id = f"U{i+1:04d}"
            users[user_id] = {
                "name": fake.name(),
                "email": fake.email(),
                "department": random.choice(self.departments),
                "role": random.choice(self.roles),
                "supervisor": f"U{random.randint(1, max(1, i)):04d}" if i > 0 else None,
                "start_date": fake.date_between(start_date="-2y", end_date="-1m"),
                "normal_login_hours": (random.randint(7, 9), random.randint(17, 19)),
                "normal_days": list(range(5))  # Monday to Friday
            }
        return users

    def generate_logon_data(self):
        """Generate login/logout data"""
        print("Generating logon data...")
        logon_data = []
        
        for day in range(self.num_days):
            current_date = self.base_date + timedelta(days=day)
            
            for user_id, user_info in self.users.items():
                is_malicious = user_id in self.malicious_users
                
                # Skip weekends for most users (unless malicious)
                if current_date.weekday() >= 5 and not is_malicious and random.random() > 0.1:
                    continue
                
                # Normal working hours or anomalous hours for malicious users
                if is_malicious and random.random() < 0.3:
                    # Malicious users sometimes login at odd hours
                    login_hour = random.choice([2, 3, 4, 22, 23, 0, 1])
                    logout_hour = login_hour + random.randint(1, 4)
                else:
                    # Normal business hours
                    start_hour, end_hour = user_info["normal_login_hours"]
                    login_hour = random.randint(start_hour, start_hour + 2)
                    logout_hour = random.randint(end_hour - 2, end_hour)
                
                # Generate login event
                login_time = current_date.replace(
                    hour=login_hour, 
                    minute=random.randint(0, 59), 
                    second=random.randint(0, 59)
                )
                
                logon_data.append({
                    "date": login_time.strftime("%m/%d/%Y"),
                    "time": login_time.strftime("%H:%M:%S"),
                    "user": user_id,
                    "pc": f"PC-{random.randint(1000, 9999)}",
                    "activity": "Logon"
                })
                
                # Generate logout event
                logout_time = current_date.replace(
                    hour=min(23, logout_hour), 
                    minute=random.randint(0, 59), 
                    second=random.randint(0, 59)
                )
                
                logon_data.append({
                    "date": logout_time.strftime("%m/%d/%Y"),
                    "time": logout_time.strftime("%H:%M:%S"),
                    "user": user_id,
                    "pc": f"PC-{random.randint(1000, 9999)}",
                    "activity": "Logoff"
                })
        
        return pd.DataFrame(logon_data)

    def generate_file_data(self):
        """Generate file access data"""
        print("Generating file access data...")
        file_data = []
        
        for day in range(self.num_days):
            current_date = self.base_date + timedelta(days=day)
            
            for user_id, user_info in self.users.items():
                is_malicious = user_id in self.malicious_users
                
                # Skip weekends for most users
                if current_date.weekday() >= 5 and random.random() > 0.2:
                    continue
                
                # Number of file accesses per day
                if is_malicious:
                    num_accesses = random.randint(10, 50)  # More activity for malicious users
                else:
                    num_accesses = random.randint(5, 25)
                
                for _ in range(num_accesses):
                    access_time = current_date + timedelta(
                        hours=random.randint(8, 18),
                        minutes=random.randint(0, 59),
                        seconds=random.randint(0, 59)
                    )
                    
                    # File selection based on user type
                    if is_malicious and random.random() < 0.4:
                        # Malicious users access more confidential files
                        category = "Confidential"
                        filename = f"Confidential_{fake.word()}{random.choice(self.file_categories[category])}"
                        filepath = f"C:\\Confidential\\{user_info['department']}\\{filename}"
                    else:
                        category = random.choice(list(self.file_categories.keys()))
                        filename = f"{fake.word()}{random.choice(self.file_categories[category])}"
                        filepath = f"C:\\Users\\{user_id}\\Documents\\{filename}"
                    
                    file_data.append({
                        "date": access_time.strftime("%m/%d/%Y"),
                        "time": access_time.strftime("%H:%M:%S"),
                        "user": user_id,
                        "pc": f"PC-{random.randint(1000, 9999)}",
                        "filename": filepath,
                        "activity": random.choice(["Open", "Copy", "Delete", "Write"])
                    })
        
        return pd.DataFrame(file_data)

    def generate_email_data(self):
        """Generate email activity data"""
        print("Generating email data...")
        email_data = []
        
        for day in range(self.num_days):
            current_date = self.base_date + timedelta(days=day)
            
            for user_id, user_info in self.users.items():
                is_malicious = user_id in self.malicious_users
                
                # Skip weekends
                if current_date.weekday() >= 5 and random.random() > 0.1:
                    continue
                
                # Email frequency
                if is_malicious:
                    num_emails = random.randint(5, 30)  # More emails for suspicious users
                else:
                    num_emails = random.randint(2, 15)
                
                for _ in range(num_emails):
                    email_time = current_date + timedelta(
                        hours=random.randint(8, 18),
                        minutes=random.randint(0, 59),
                        seconds=random.randint(0, 59)
                    )
                    
                    # Recipient selection
                    if is_malicious and random.random() < 0.3:
                        # Malicious users sometimes email external addresses
                        to_address = fake.email()
                    else:
                        # Normal internal communication
                        other_user = random.choice(list(self.users.keys()))
                        to_address = f"{other_user}@{random.choice(self.domains)}"
                    
                    # Attachment characteristics
                    has_attachment = random.random() < 0.3
                    attachment_size = 0
                    if has_attachment:
                        if is_malicious and random.random() < 0.5:
                            # Malicious users send larger attachments
                            attachment_size = random.randint(10000, 50000000)  # 10KB to 50MB
                        else:
                            attachment_size = random.randint(1000, 5000000)  # 1KB to 5MB
                    
                    email_data.append({
                        "date": email_time.strftime("%m/%d/%Y"),
                        "time": email_time.strftime("%H:%M:%S"),
                        "user": user_id,
                        "pc": f"PC-{random.randint(1000, 9999)}",
                        "to": to_address,
                        "cc": "",
                        "bcc": "",
                        "from": f"{user_id}@{random.choice(self.domains)}",
                        "activity": "Send",
                        "size": random.randint(1000, 10000) + attachment_size,
                        "attachments": random.randint(0, 3) if has_attachment else 0,
                        "content": fake.sentence()
                    })
        
        return pd.DataFrame(email_data)

    def generate_device_data(self):
        """Generate USB device usage data"""
        print("Generating device data...")
        device_data = []
        
        for day in range(self.num_days):
            current_date = self.base_date + timedelta(days=day)
            
            for user_id, user_info in self.users.items():
                is_malicious = user_id in self.malicious_users
                
                # USB usage probability
                if is_malicious:
                    use_usb_prob = 0.4  # Higher probability for malicious users
                else:
                    use_usb_prob = 0.1
                
                if random.random() < use_usb_prob:
                    connect_time = current_date + timedelta(
                        hours=random.randint(9, 17),
                        minutes=random.randint(0, 59),
                        seconds=random.randint(0, 59)
                    )
                    
                    device_data.append({
                        "date": connect_time.strftime("%m/%d/%Y"),
                        "time": connect_time.strftime("%H:%M:%S"),
                        "user": user_id,
                        "pc": f"PC-{random.randint(1000, 9999)}",
                        "activity": "Connect",
                        "device_type": "USB"
                    })
                    
                    # Disconnect event
                    disconnect_time = connect_time + timedelta(minutes=random.randint(5, 120))
                    device_data.append({
                        "date": disconnect_time.strftime("%m/%d/%Y"),
                        "time": disconnect_time.strftime("%H:%M:%S"),
                        "user": user_id,
                        "pc": f"PC-{random.randint(1000, 9999)}",
                        "activity": "Disconnect",
                        "device_type": "USB"
                    })
        
        return pd.DataFrame(device_data)

    def generate_http_data(self):
        """Generate web browsing/HTTP data"""
        print("Generating HTTP data...")
        http_data = []
        
        for day in range(self.num_days):
            current_date = self.base_date + timedelta(days=day)
            
            for user_id, user_info in self.users.items():
                is_malicious = user_id in self.malicious_users
                
                # Skip weekends
                if current_date.weekday() >= 5 and random.random() > 0.2:
                    continue
                
                # Web browsing frequency
                num_requests = random.randint(20, 100)
                
                for _ in range(num_requests):
                    request_time = current_date + timedelta(
                        hours=random.randint(8, 18),
                        minutes=random.randint(0, 59),
                        seconds=random.randint(0, 59)
                    )
                    
                    # Website selection based on user type
                    if is_malicious and random.random() < 0.3:
                        # Malicious users visit suspicious sites
                        if random.random() < 0.4:
                            url = f"http://{random.choice(self.websites['suspicious'])}/{fake.uri_path()}"
                        elif random.random() < 0.3:
                            url = f"http://{random.choice(self.websites['job_sites'])}/{fake.uri_path()}"
                        else:
                            category = random.choice(list(self.websites.keys()))
                            url = f"http://{random.choice(self.websites[category])}/{fake.uri_path()}"
                    else:
                        # Normal browsing
                        if random.random() < 0.6:
                            url = f"http://{random.choice(self.websites['work_related'])}/{fake.uri_path()}"
                        else:
                            category = random.choice(["social", "news"])
                            url = f"http://{random.choice(self.websites[category])}/{fake.uri_path()}"
                    
                    http_data.append({
                        "date": request_time.strftime("%m/%d/%Y"),
                        "time": request_time.strftime("%H:%M:%S"),
                        "user": user_id,
                        "pc": f"PC-{random.randint(1000, 9999)}",
                        "url": url,
                        "activity": "GET",
                        "content": random.choice(["text/html", "application/json", "text/plain", "image/jpeg"])
                    })
        
        return pd.DataFrame(http_data)

def main():
    """Main function to generate all datasets"""
    print("=== CMU CERT Dataset (v6) Synthetic Data Generator ===")
    print("This script generates synthetic insider threat data")
    print("that mimics the structure of the CMU CERT Dataset.\n")
    
    # Configuration
    NUM_USERS = 1000
    NUM_DAYS = 365
    BASE_DATE = "2024-01-01"
    OUTPUT_DIR = "cert_synthetic_data"
    
    print(f"Configuration:")
    print(f"- Number of users: {NUM_USERS}")
    print(f"- Time period: {NUM_DAYS} days")
    print(f"- Start date: {BASE_DATE}")
    print(f"- Output directory: {OUTPUT_DIR}\n")
    
    # Create output directory
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    # Initialize generator
    generator = CERTDataGenerator(NUM_USERS, NUM_DAYS, BASE_DATE)
    
    print(f"Generated {len(generator.malicious_users)} malicious users out of {NUM_USERS} total users")
    print(f"Malicious users: {generator.malicious_users[:5]}...\n")
    
    # Generate datasets
    datasets = {
        "logon": generator.generate_logon_data(),
        "file": generator.generate_file_data(),
        "email": generator.generate_email_data(),
        "device": generator.generate_device_data(),
        "http": generator.generate_http_data()
    }
    
    # Save datasets
    print("\nSaving datasets...")
    for name, df in datasets.items():
        filename = f"{OUTPUT_DIR}/{name}.csv"
        df.to_csv(filename, index=False)
        print(f"- {name}.csv: {len(df):,} records")
    
    # Save user information and malicious user list
    user_info_file = f"{OUTPUT_DIR}/users.json"
    with open(user_info_file, 'w') as f:
        json.dump(generator.users, f, indent=2, default=str)
    
    malicious_users_file = f"{OUTPUT_DIR}/malicious_users.txt"
    with open(malicious_users_file, 'w') as f:
        for user in generator.malicious_users:
            f.write(f"{user}\n")
    
    print(f"\nAdditional files:")
    print(f"- users.json: User profiles and information")
    print(f"- malicious_users.txt: List of insider threat users")
    
    # Generate summary statistics
    total_records = sum(len(df) for df in datasets.values())
    print(f"\n=== Summary ===")
    print(f"Total records generated: {total_records:,}")
    print(f"Estimated size: ~{total_records * 100 / 1024 / 1024:.1f} MB")
    print(f"Files saved to: {OUTPUT_DIR}/")
    
    print(f"\nDataset structure matches CMU CERT format:")
    print(f"- Logon data: Login/logout activities")
    print(f"- File data: File access, copy, delete operations")
    print(f"- Email data: Email sending with attachments")
    print(f"- Device data: USB device connect/disconnect")
    print(f"- HTTP data: Web browsing activities")
    
    print(f"\nInsider threat patterns included:")
    print(f"- Unusual login hours (early morning, late night)")
    print(f"- Excessive file access to confidential documents")
    print(f"- Large email attachments to external addresses")
    print(f"- Frequent USB device usage")
    print(f"- Visits to job sites and suspicious websites")

if __name__ == "__main__":
    # Install required packages if not available
    try:
        import pandas as pd
        import numpy as np
        from faker import Faker
    except ImportError:
        print("Installing required packages...")
        import subprocess
        import sys
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pandas", "numpy", "faker"])
        import pandas as pd
        import numpy as np
        from faker import Faker
    
    main()