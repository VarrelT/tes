## Docker for Beginners

### Installation

#### Windows

- Install WSL on Windows: [WSL](https://learn.microsoft.com/en-us/windows/wsl/install)
- Follow along this installation guide for [docker on WSL](https://docs.docker.com/desktop/features/wsl/)


#### macOS

* Download **Docker Desktop** from:
  [https://www.docker.com/products/docker-desktop](https://www.docker.com/products/docker-desktop)
* Install and start Docker Desktop

#### Linux

```bash
# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sh get-docker.sh

# Install Docker Compose
sudo apt-get install docker-compose
```

or 

```bash
sudo apt update
sudo apt install -y ca-certificates curl gnupg
sudo install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg
sudo chmod a+r /etc/apt/keyrings/docker.gpg

echo \
  "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu \
  $(. /etc/os-release && echo "$VERSION_CODENAME") stable" | \
  sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
```

Run Docker without sudo (optional, common):

```bash
sudo usermod -aG docker $USER
# log out and log back in
```

### Verify Docker Installation

```bash
docker --version
docker-compose --version
```


### Basic Docker commands

List running containers:

```bash
docker ps
```

List all containers:

```bash
docker ps -a
```

Images:

```bash
docker images
```

Logs:

```bash
docker logs <container_name_or_id>
```

Shell into container:

```bash
docker exec -it <container_name_or_id> bash
```

### Use case: Host a simple Python web using Docker

We’ll use **Python + Flask** because it’s lightweight and very common.

---

#### 1) Navigate to `python-docker-demo` folder

```bash
cd python-docker-demo
```

There are placeholder files, such as: `app.py`, `docker-compose.yml`, `Dockerfile`, and `requirements.txt`.

---

#### 2) On `app.py` file

Copy the script below to `app.py`

```python
from flask import Flask
from datetime import datetime

app = Flask(__name__)

@app.route("/")
def hello():
    return f"""
    <h1>Hello from Python in Docker!</h1>
    <p>Time: {datetime.utcnow().isoformat()} UTC</p>
    """

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
```

Why this matters:

* `0.0.0.0` → allows access from outside the container
* `5000` → Flask default port

---

#### 3) On `requirements.txt` file

Copy the script below to `requirements.txt`

```txt
flask
```

---

#### 4) On `Dockerfile` file

Copy the script below to `Dockerfile`

```dockerfile
FROM python:3.12-slim

# Set working directory inside container
WORKDIR /app

# Copy dependency file first (better layer caching)
COPY requirements.txt .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY app.py .

# Expose Flask port
EXPOSE 5000

# Run the application
CMD ["python", "app.py"]
```

Mental model:

* **FROM** → base image
* **WORKDIR** → where code lives in container
* **COPY / RUN** → install + app code
* **CMD** → what runs when container starts

---

#### 5) Build image

Run this command on terminal 

```bash
docker build -t python-web:1.0 .
```

---

#### 6) Run container

Once the build process is finished, run this command on terminal:

```bash
docker run --rm -p 8080:5000 python-web:1.0
```

Explanation:

* `8080` → your machine
* `5000` → container (Flask)
* `--rm` → auto-delete container when stopped

---

#### 7) Open in browser

👉 [http://localhost:8080](http://localhost:8080)

You should see:

```
Hello from Python in Docker!
Time: 2026-02-08T...
```

To stop the container:

* `Ctrl + C`


#### 8) Run with `docker-compose.yaml` file

On a file called **`docker-compose.yml`** (in the same folder as your Dockerfile), copy this script below:

```yaml
version: "3.9"

services:
  app:
    build: .
    container_name: flask_app
    ports:
      - "8080:5000"
    restart: unless-stopped
```


Explanation of each code:

```yaml
services:
```

* All containers live under `services`

```yaml
  app:
```

* Service name (you can name it anything)

```yaml
    build: .
```

* Build image using the **Dockerfile in current folder**

```yaml
    container_name: flask_app
```

* Optional, but makes `docker ps` nicer to read

```yaml
    ports:
      - "5000:5000"
```

* `host:container`
* Open `localhost:5000` → forwarded to container port `5000`

```yaml
    restart: unless-stopped
```

* Container auto-restarts unless you manually stop it

#### 9) Run the app with docker-compose
From the project folder (inside `python-docker-demo` directory), run:

```bash
docker compose up

# If you want to rebuild pre-built docker:
docker compose up --build

# If you don’t want logs in your terminal, use `-d`:
docker compose up --build -d

```

##### What happens:

1. Docker builds image from your Dockerfile
2. Installs Python dependencies
3. Runs `python app.py`
4. Flask is available at: [http://localhost:5000](http://localhost:5000)


Check status:

```bash
docker compose ps
```

View logs:

```bash
docker compose logs -f
```

#### 10) Stop everything

```bash
docker compose down
```

---