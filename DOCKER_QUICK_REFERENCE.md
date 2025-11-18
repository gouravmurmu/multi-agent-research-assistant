# ⚡ Quick Reference - Docker Compose Deployment

## 🎯 One-Line Status Check

```bash
docker-compose ps
```

**Expected Output:**
```
NAME                       STATUS              PORTS
research-assistant-redis   Up (healthy)        6379
research-assistant-ui      Up (healthy)        8501
```

---

## 🚀 Quick Commands

### Start/Stop
```bash
docker-compose up -d           # Start all services
docker-compose stop            # Stop all services
docker-compose restart         # Restart all services
docker-compose down            # Stop and remove containers
```

### Logs
```bash
docker-compose logs -f         # Follow all logs
docker-compose logs -f streamlit
docker-compose logs -f redis
```

### Access
```bash
http://localhost:8501          # Streamlit UI
```

---

## 🧪 Quick Tests

### Test Redis
```bash
docker exec research-assistant-redis redis-cli -a redis123 ping
# Response: PONG
```

### Test Streamlit
```bash
# Open browser: http://localhost:8501
# Should load the app interface
```

### Test Cache
```bash
docker exec research-assistant-redis redis-cli -a redis123 KEYS "*"
# Shows cached items
```

---

## 📊 Monitor

### Container Status
```bash
docker stats research-assistant-ui research-assistant-redis
```

### View Logs
```bash
docker-compose logs --tail=50
```

---

## 🔧 Common Fixes

### Restart a Service
```bash
docker-compose restart streamlit
```

### Rebuild and Start
```bash
docker-compose up -d --build
```

### Full Reset
```bash
docker-compose down -v
docker-compose up -d --build
```

### Update After Code Changes
```bash
git pull
docker-compose up -d --build
```

---

## 📍 Access From Other Machines

Replace `localhost` with your machine's IP:
```
http://192.168.X.X:8501
```

Get your IP:
- **Windows**: `ipconfig | findstr IPv4`
- **Mac/Linux**: `ifconfig | grep inet`

---

## 💡 Performance Tips

1. **Cache hits**: Run the same query twice for instant results
2. **Batch queries**: Embedding batch size = 32 (configurable in .env)
3. **Monitor cache**: `docker exec research-assistant-redis redis-cli -a redis123 INFO stats`
4. **Free memory**: `docker exec research-assistant-redis redis-cli -a redis123 FLUSHDB`

---

## 🆘 When Something's Wrong

1. **Check status**: `docker-compose ps`
2. **View logs**: `docker-compose logs --tail=100`
3. **Restart**: `docker-compose restart`
4. **Full reset**: `docker-compose down && docker-compose up -d --build`

---

**More details:** See `DOCKER_COMPOSE_DEPLOYMENT.md`
