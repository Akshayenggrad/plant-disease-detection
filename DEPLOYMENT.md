# 🚀 Deployment Guide

## Table of Contents
1. [Local Development](#local-development)
2. [Production Deployment](#production-deployment)
3. [Docker Deployment](#docker-deployment)
4. [Cloud Deployment](#cloud-deployment)
5. [Performance Optimization](#performance-optimization)

---

## Local Development

### Running on Development Server
```bash
python app.py
```
Access at: http://localhost:5000

---

## Production Deployment

### Using Gunicorn (Recommended for Linux/Mac)

#### Install Gunicorn
```bash
pip install gunicorn
```

#### Create gunicorn_config.py
```python
# gunicorn_config.py
bind = "0.0.0.0:5000"
workers = 4
worker_class = "sync"
worker_connections = 1000
timeout = 120
keepalive = 5
errorlog = "logs/error.log"
accesslog = "logs/access.log"
loglevel = "info"
```

#### Run with Gunicorn
```bash
gunicorn -c gunicorn_config.py app:app
```

#### Run as Background Service
```bash
gunicorn -c gunicorn_config.py app:app --daemon
```

### Using Waitress (Recommended for Windows)

#### Install Waitress
```bash
pip install waitress
```

#### Run with Waitress
```bash
waitress-serve --listen=0.0.0.0:5000 app:app
```

---

## Docker Deployment

### Build Docker Image
```bash
docker build -t plant-disease-detection .
```

### Run Docker Container
```bash
docker run -d \
  -p 5000:5000 \
  -v $(pwd)/models:/app/models \
  -v $(pwd)/static/uploads:/app/static/uploads \
  --name plant-disease-app \
  plant-disease-detection
```

### Using Docker Compose
```bash
docker-compose up -d
```

### Check Container Status
```bash
docker ps
docker logs plant-disease-app
```

### Stop Container
```bash
docker-compose down
# or
docker stop plant-disease-app
```

---

## Cloud Deployment

### Heroku

#### 1. Create Procfile
```
web: gunicorn app:app
```

#### 2. Create runtime.txt
```
python-3.9.18
```

#### 3. Deploy
```bash
# Login to Heroku
heroku login

# Create app
heroku create plant-disease-detection

# Add buildpack
heroku buildpacks:set heroku/python

# Deploy
git add .
git commit -m "Initial deployment"
git push heroku main

# Open app
heroku open
```

#### 4. Scale
```bash
heroku ps:scale web=1
```

### AWS Elastic Beanstalk

#### 1. Install EB CLI
```bash
pip install awsebcli
```

#### 2. Initialize
```bash
eb init -p python-3.9 plant-disease-detection
```

#### 3. Create Environment
```bash
eb create plant-disease-env
```

#### 4. Deploy
```bash
eb deploy
```

#### 5. Open
```bash
eb open
```

### Google Cloud Platform (App Engine)

#### 1. Create app.yaml
```yaml
runtime: python39
entrypoint: gunicorn -b :$PORT app:app

instance_class: F2

automatic_scaling:
  target_cpu_utilization: 0.65
  min_instances: 1
  max_instances: 10
```

#### 2. Deploy
```bash
gcloud app deploy
```

### Azure App Service

#### 1. Create startup.sh
```bash
#!/bin/bash
gunicorn --bind=0.0.0.0 --timeout 600 app:app
```

#### 2. Deploy via Azure CLI
```bash
az webapp up --name plant-disease-detection --runtime "PYTHON:3.9"
```

---

## Performance Optimization

### 1. Model Optimization

#### Use TensorFlow Lite
```python
# Convert to TFLite
import tensorflow as tf

converter = tf.lite.TFLiteConverter.from_keras_model(model)
converter.optimizations = [tf.lite.Optimize.DEFAULT]
tflite_model = converter.convert()

# Save
with open('models/model.tflite', 'wb') as f:
    f.write(tflite_model)
```

#### Use TensorFlow Serving
```bash
# Pull TF Serving image
docker pull tensorflow/serving

# Run
docker run -p 8501:8501 \
  --mount type=bind,source=$(pwd)/models,target=/models/plant_disease \
  -e MODEL_NAME=plant_disease \
  -t tensorflow/serving
```

### 2. Caching

#### Add Redis for Results Caching
```python
# Install redis
pip install redis

# In app.py
import redis
import hashlib

redis_client = redis.Redis(host='localhost', port=6379, db=0)

def get_cache_key(image_path):
    with open(image_path, 'rb') as f:
        return hashlib.md5(f.read()).hexdigest()

# In predict route
cache_key = get_cache_key(filepath)
cached_result = redis_client.get(cache_key)

if cached_result:
    return jsonify(json.loads(cached_result))

# ... make prediction ...

redis_client.setex(cache_key, 3600, json.dumps(result))
```

### 3. Load Balancing

#### Nginx Configuration
```nginx
upstream plant_disease {
    server 127.0.0.1:5001;
    server 127.0.0.1:5002;
    server 127.0.0.1:5003;
    server 127.0.0.1:5004;
}

server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://plant_disease;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    location /static {
        alias /path/to/static;
    }
}
```

### 4. Database for Logging

#### SQLite for Request Logging
```python
import sqlite3
from datetime import datetime

def log_prediction(image_name, disease, confidence):
    conn = sqlite3.connect('predictions.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS predictions
        (id INTEGER PRIMARY KEY, timestamp TEXT, image TEXT, 
         disease TEXT, confidence REAL)
    ''')
    
    cursor.execute(
        'INSERT INTO predictions VALUES (NULL, ?, ?, ?, ?)',
        (datetime.now().isoformat(), image_name, disease, confidence)
    )
    
    conn.commit()
    conn.close()
```

### 5. Monitoring

#### Health Check Endpoint (already included)
```python
@app.route('/health')
def health():
    return jsonify({'status': 'healthy'})
```

#### Add Prometheus Metrics
```bash
pip install prometheus-flask-exporter
```

```python
from prometheus_flask_exporter import PrometheusMetrics

metrics = PrometheusMetrics(app)
```

---

## Security Best Practices

### 1. Environment Variables
```bash
# .env file
SECRET_KEY=your-secret-key-here
MODEL_PATH=models/plant_disease_model.h5
MAX_CONTENT_LENGTH=16777216
```

```python
# In app.py
from dotenv import load_dotenv
load_dotenv()

app.config['SECRET_KEY'] = os.getenv('SECRET_KEY')
```

### 2. HTTPS Configuration
```bash
# Generate self-signed cert (development)
openssl req -x509 -newkey rsa:4096 -nodes \
  -out cert.pem -keyout key.pem -days 365

# Run with SSL
python app.py --cert cert.pem --key key.pem
```

### 3. Rate Limiting
```bash
pip install flask-limiter
```

```python
from flask_limiter import Limiter

limiter = Limiter(
    app,
    key_func=lambda: request.remote_addr,
    default_limits=["200 per day", "50 per hour"]
)

@app.route('/predict', methods=['POST'])
@limiter.limit("10 per minute")
def predict():
    # ... prediction code ...
```

---

## Maintenance

### Update Model
```bash
# Train new model
python train_model.py

# Backup old model
mv models/plant_disease_model.h5 models/plant_disease_model_backup.h5

# Restart service
docker-compose restart  # or relevant command
```

### Monitor Logs
```bash
# Docker logs
docker logs -f plant-disease-app

# Gunicorn logs
tail -f logs/error.log
tail -f logs/access.log
```

### Backup
```bash
# Backup models and data
tar -czf backup_$(date +%Y%m%d).tar.gz models/ static/uploads/
```

---

## Troubleshooting

### High Memory Usage
- Reduce batch size in inference
- Use TensorFlow Lite
- Implement model quantization

### Slow Response Time
- Add caching
- Use CDN for static files
- Optimize image preprocessing

### Connection Timeout
- Increase worker timeout in Gunicorn config
- Scale workers horizontally

---

## Scaling Checklist

- [ ] Use production WSGI server (Gunicorn/Waitress)
- [ ] Enable HTTPS
- [ ] Set up load balancing
- [ ] Implement caching
- [ ] Add monitoring and logging
- [ ] Configure auto-scaling
- [ ] Set up backups
- [ ] Implement rate limiting
- [ ] Use CDN for static assets
- [ ] Optimize model size

---

**Version**: 1.0.0  
**Last Updated**: 2024
