import subprocess
import sys
import os

def install_requirements():
    for package in ["confluent-kafka", "pandas"]:
        try:
            __import__(package.replace("-", "_"))
        except ImportError:
            print(f"installing {package}...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", package, "-i", "https://pypi.tuna.tsinghua.edu.cn/simple"])

install_requirements()

from confluent_kafka import Consumer, KafkaError
import pandas as pd
import json
import uuid
import math

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
csv_path = os.path.join(BASE_DIR, "github_final_data.csv")

def sanitize(record):
    for k, v in record.items():
        if isinstance(v, float) and math.isnan(v):
            record[k] = None
    return record

def main():
    conf = {
        'bootstrap.servers': 'localhost:19092',
        'group.id': f"dumper_{uuid.uuid4().hex[:6]}",
        'auto.offset.reset': 'earliest', 
        'enable.auto.commit': False
    }

    c = Consumer(conf)
    c.subscribe(['github_events_raw'])
    
    print(f"loading Redpanda data...")
    all_messages = []
    
    try:
        empty_count = 0
        while empty_count < 5:
            msg = c.poll(2.0)
            if msg is None:
                empty_count += 1
                continue
            
            empty_count = 0
            if msg.error():
                continue
            
            data = sanitize(json.loads(msg.value().decode('utf-8')))
            all_messages.append(data)

        if all_messages:
            df = pd.DataFrame(all_messages)
            df.to_csv(csv_path, index=False, encoding='utf-8-sig')
            print(f"success and save to: {csv_path}")
        else:
            print("warning")
            
    finally:
        c.close()

if __name__ == "__main__":
    main()