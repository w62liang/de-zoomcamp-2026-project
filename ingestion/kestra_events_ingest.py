import os
import json
import requests
import pandas as pd
import sys

def log(msg):
    print(f"DEBUG: {msg}", flush=True)


broker = os.environ.get("KAFKA_BROKER", "host.docker.internal:19092")
GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN")
LAST_ID = int(os.environ.get("LAST_EVENT_ID", 0))

def get_repo_language(repo_name):
    headers = {"Accept": "application/vnd.github.v3+json"}
    if GITHUB_TOKEN: headers["Authorization"] = f"token {GITHUB_TOKEN}"
    try:
        url = f"https://api.github.com/repos/{repo_name}"
        r = requests.get(url, headers=headers, timeout=5)
        return r.json().get("language", "Unknown") if r.status_code == 200 else "Unknown"
    except:
        return "Unknown"

def run():
    try:
        from confluent_kafka import Producer
        producer = Producer({'bootstrap.servers': broker})
    except Exception as e:
        producer = None

    url = "https://api.github.com/events?per_page=100"
    headers = {"Accept": "application/vnd.github.v3+json"}
    if GITHUB_TOKEN: headers["Authorization"] = f"token {GITHUB_TOKEN}"

    try:
        resp = requests.get(url, headers=headers, timeout=10)
        if resp.status_code != 200:
            print('::{"outputs":{"new_last_id":"' + str(LAST_ID) + '"}}::')
            return

        events = resp.json()
        new_events = [e for e in events if int(e['id']) > LAST_ID]
        
        if not new_events:
            print('::{"outputs":{"new_last_id":"' + str(LAST_ID) + '"}}::')
            return

        max_id = max([int(e['id']) for e in new_events])
        records = []

        for e in new_events:
            event_type = e['type']
            repo_name = e['repo']['name']
            lang = get_repo_language(repo_name) if event_type in ["CreateEvent", "PushEvent"] else "N/A"
            
            row = {
                "event_id": e['id'],
                "type": event_type,
                "repo_name": repo_name,
                "language": str(lang),
                "created_at": e['created_at']
            }
            records.append(row)
            
            if producer:
                producer.produce('github_events_raw', key=repo_name, value=json.dumps(row))

        if producer: producer.flush()

        df = pd.DataFrame(records)
        file_path = "/app/scripts/github_metrics.csv"
        df.to_csv(file_path, mode='a', header=not os.path.exists(file_path), index=False)
        
        output_json = '::{"outputs":{"new_last_id":"' + str(max_id) + '"}}::'
        print(output_json)

    except Exception as e:
        print('::{"outputs":{"new_last_id":"' + str(LAST_ID) + '"}}::')

if __name__ == "__main__":
    run()