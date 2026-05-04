import time
from chalice import Chalice, Response
import boto3
import json
import logging

app = Chalice(app_name='telehealth-api')
app.log.setLevel(logging.INFO)

S3_CLIENT = boto3.client('s3')
BUCKET_NAME = 'ds5220project3'

@app.route('/')
def index():
    return {
        "about": "Tracks competitive metrics and bidding costs for Telehealth keywords.",
        "resources": ["current", "trend", "plot"]
    }

@app.route('/current')
def current():
    try:
        response = S3_CLIENT.list_objects_v2(Bucket=BUCKET_NAME)
        if 'Contents' not in response:
            return {"response": "No data found in S3."}

        # Get the most recent file from your list (virtual_health or telemedicine)
        latest = sorted(response['Contents'], key=lambda x: x['LastModified'], reverse=True)[0]
        obj = S3_CLIENT.get_object(Bucket=BUCKET_NAME, Key=latest['Key'])
        full_data = json.loads(obj['Body'].read().decode('utf-8'))
        
        # Based on your Ingestion Lambda: raw_data -> "api_results" -> "0"
        results = full_data.get('api_results', {})
        
        # Pull the first keyword entry (it's a dict with keys like "0", "1", etc.)
        if isinstance(results, dict) and "0" in results:
            top = results["0"]
        elif isinstance(results, list) and len(results) > 0:
            top = results[0]
        else:
            # Final fallback: just get the first value available
            top = next(iter(results.values())) if results else {}

        if not top:
            return {"response": "Found file, but no keyword entries inside."}

        name = top.get('text', 'N/A')
        low = float(top.get('low_bid', 0))
        high = float(top.get('high_bid', 0))
        avg_cpc = (low + high) / 2
        comp_idx = top.get('competition_index', 'N/A')

        return {"response": f"Latest for '{name}': Avg CPC is ${avg_cpc:.2f} (Competition Index: {comp_idx})."}

    except Exception as e:
        app.log.error(f"Parsing failed: {str(e)}")
        return {"response": f"Parsing Error: {str(e)}"}

@app.route('/trend')
def trend():
    # Simplest way to hit the 'trend' deliverable using your existing data
    try:
        response = S3_CLIENT.list_objects_v2(Bucket=BUCKET_NAME)
        latest = sorted(response['Contents'], key=lambda x: x['LastModified'], reverse=True)[0]
        obj = S3_CLIENT.get_object(Bucket=BUCKET_NAME, Key=latest['Key'])
        full_data = json.loads(obj['Body'].read().decode('utf-8'))
        
        results = full_data.get('api_results', {})
        top = results.get("0") if isinstance(results, dict) else results[0]
        
        t_val = top.get('trend', 0)
        return {"response": f"The current search trend for '{top.get('text')}' is {t_val}%."}
    except:
        return {"response": "Trend data currently unavailable."}

@app.route('/plot')
def plot():
    import json
    import boto3
    from chalice import Response
    
    s3 = boto3.client('s3')
    bucket_name = "ds5220project3"
    
    all_dates = []
    all_prices = []

    try:
        response = s3.list_objects_v2(Bucket=bucket_name)
        if 'Contents' in response:
            # Sort files by date so the line chart flows correctly
            files = sorted(response['Contents'], key=lambda x: x['LastModified'])
            
            for file in files:
                if 'virtual_health' in file['Key']:
                    try:
                        obj = s3.get_object(Bucket=bucket_name, Key=file['Key'])
                        data = json.loads(obj['Body'].read().decode('utf-8'))
                        
                        # Extract the price logic
                        results = data.get('api_results', {})
                        # Try to get key "0", if not, try index 0, otherwise None
                        top = results.get("0") if isinstance(results, dict) else (results[0] if results else None)

                        if top:
                            low = float(top.get('low_bid', 0))
                            high = float(top.get('high_bid', 0))
                            avg_cpc = (low + high) / 2
                            
                    
                            timestamp = file['LastModified'].strftime('%m/%d %H:%M')
                            
                            all_dates.append(timestamp)
                            all_prices.append(avg_cpc)
                    except:
                        continue # Skip any bad files silently

        # Convert Python lists to JavaScript-safe strings
        js_labels = json.dumps(all_dates)
        js_data = json.dumps(all_prices)

        html_content = f"""
        <html>
            <head>
                <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
                <style>body {{ font-family: sans-serif; text-align: center; padding: 20px; }}</style>
            </head>
            <body>
                <h2>Telehealth Bidding Trend </h2>
                <div style="width: 800px; margin: auto;"><canvas id="trendChart"></canvas></div>
                <script>
                    new Chart(document.getElementById('trendChart'), {{
                        type: 'line',
                        data: {{
                            labels: {js_labels},
                            datasets: [{{
                                label: 'Avg CPC ($)',
                                data: {js_data},
                                borderColor: '#4CAF50',
                                backgroundColor: 'rgba(76, 175, 80, 0.1)',
                                fill: true,
                                tension: 0.3
                            }}]
                        }},
                        options: {{ scales: {{ y: {{ beginAtZero: true }} }} }}
                    }});
                </script>
            </body>
        </html>
        """
        return Response(body=html_content, status_code=200, headers={'Content-Type': 'text/html'})

    except Exception as e:
        return Response(body=f"Error Detail: {str(e)}", status_code=500)