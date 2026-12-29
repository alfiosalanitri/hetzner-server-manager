# Hetzner Server Manager 🖥️⚙️

A simple, self-hosted web application to manage multiple Hetzner Cloud servers and projects from a single, clean interface. Built with Python, Flask, and Tailwind CSS, and fully containerized with Docker. 🐳🐍

> 📖 Full write-up (how it works, design choices, limitations): [alfiosalanitri.it/projects/hetzner-server-manager](https://www.alfiosalanitri.it/projects/hetzner-server-manager)

## Screenshots 📷

![Dashboard](preview/dashboard.png)

![Project Page](preview/project.png)

![Modal Confirm](preview/project-modal.png)

## Features ⭐

* **Multi-Project Management**: Securely add and manage multiple Hetzner Cloud projects. 🔐
* **Encrypted API Tokens**: API tokens are encrypted at rest in the database for enhanced security. 🔒
* **Modern Dashboard**: A responsive, card-based dashboard to monitor all your servers. 📊
* **Core Server Actions**: Power on, shutdown, and reboot servers with a single click. ⚡🔄
* **Styled Confirmation Modals**: Prevent accidental actions with sleek, non-intrusive confirmation modals. ✔️
* **Dark/Light Mode**: Theme toggler with `localStorage` persistence for user preferences. 🌙☀️
* **User-Friendly UX**: Features like copy-to-clipboard for IP addresses and real-time status indicators. 📋🟢🔴
* **Dockerized**: Easily deploy with a single command using Docker and Docker Compose. 🐳

## Tech Stack 🛠️

* **Backend**: Python, Flask, Gunicorn 🐍🔥
* **Database**: SQLite with Flask-SQLAlchemy 🗄️
* **Frontend**: Tailwind CSS, Alpine.js 🎨⚡
* **Tooling**: Node.js/npm (for asset compilation), Docker, Docker Compose 📦

---

## 🛠️ Development Setup

Use this method if you want to run the app in development mode, contribute to the project, or customize the code.

### Prerequisites 📋

* [Docker](https://docs.docker.com/get-docker/) 🐳
* [Docker Compose](https://docs.docker.com/compose/install/) (optional, for dev DB or Redis)
* Python 3.10+ 🐍
* Node.js and npm 📦

### Steps 🚀

1. **Clone the repository:**

```bash
git clone <your-repository-url>
cd hetzner-server-manager
````

2. **Create the environment file:**

```bash
cp .env.example .env
```

3. **Create and activate a Python virtual environment:**

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

4. **Install Python dependencies:**

```bash
pip install -r requirements.txt
```

5. **Generate a secret encryption key:**

```bash
docker run --rm ghcr.io/alfiosalanitri/docker-fernet-key-generator:latest
```

Paste the key into `.env` under `SECRET_ENCRYPTION_KEY`.

6. **Generate a secret key:**

```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

Paste the key into `.env` under `SECRET_KEY`.

7. **Enable Debug Mode:**

Set Debug mode to true into `.env` under `FLASK_DEBUG`.

8. **Install Node.js dependencies:**

```bash
npm install
```

9. **Initialize the database:**

```bash
flask db upgrade
```

10. **Run the application:**

Open two terminals:

* **Terminal 1:** Tailwind watcher

```bash
npm run dev
```

* **Terminal 2:** Flask development server

```bash
python ./app.py
```

11. **Access the app:**

Navigate to [http://localhost:5000](http://localhost:5000) 🌐

> The database will be created in the `data/` folder. 📂

---

## 🧪 Running Tests

To ensure your changes work as expected or to simply verify the app, you can run automated tests! ⚙️✅

### Setup

Make sure you have the development dependencies installed (including testing tools):

```bash
pip install -r requirements-dev.txt
```

### Run Tests

Use `pytest` to run all tests:

```bash
pytest
```

You should see output with passed/failed tests. Tests cover models, forms, utils, and routes.

---

## 🚀 Production Setup (Docker)

If you want to deploy the app in **production**, you can use the prebuilt Docker image with minimal configuration.

### Prerequisites 📋

* [Docker](https://docs.docker.com/get-docker/) 🐳
* [Docker Compose](https://docs.docker.com/compose/install/)

### Steps (use the pre built image) 🏗️

```text
ghcr.io/alfiosalanitri/hetzner-server-manager:latest
```

1. **Create and edit your `.env` file:**

```bash
vim .env
```

Add your `SECRET_ENCRYPTION_KEY`, `SECRET_KEY` and `FLASK_DEBUG=false`.

💡 Tip: You can generate a valid `SECRET_ENCRYPTION_KEY` using [https://fernetkeygen.com](https://fernetkeygen.com)

2. **Create the docker-compose.yml file:** 

```bash
services:
  web:
    image: ghcr.io/alfiosalanitri/hetzner-server-manager:latest
    ports:
      - "127.0.0.1:5000:5000"
    volumes:
      - ./data/instance:/app/instance
    env_file:
      - .env
    restart: unless-stopped
```

3. **Run the container:**

```bash
docker compose up -d
```
---

### Steps (create your image) 🏗️

1. **Clone this repository:**

```bash
git clone https://github.com/alfiosalanitri/hetzner-server-manager.git
```
2. **Create and edit your `.env` file:**

```bash
co .env.example .env
```

3. **Run the container:**

```bash
docker compose up --build -d
```
---

The app will be available at [http://localhost:5000](http://localhost:5000) 🌐

> 🔒 The port is published on `127.0.0.1` only, so the app is reachable just from the machine running Docker. To use it from another device, see [Remote access](#remote-access).

---

## ✅ Docker Image Compatibility

The Docker image has been successfully tested on the following platforms:

| Platform        | Architecture | Status   |
| --------------- | ------------ | -------- |
| Arch Linux      | x86\_64      | ✅ Tested |
| Ubuntu 22.04+   | x86\_64      | ✅ Tested |
| Raspberry Pi OS | ARMv7/ARM64  | ✅ Tested |

> ℹ️ If you encounter issues running the container on other systems, feel free to open an issue.

---

## 🔐 Environment Variables

The following variable is required in your `.env` file:

* `SECRET_ENCRYPTION_KEY`: Used to encrypt and decrypt Hetzner API tokens. 🔑

> ⚠️ If you lose this key, previously saved projects will become inaccessible.

* `SECRET_KEY`: Used for securely signing session cookies and other cryptographic operations.

* `FLASK_DEBUG`: Enable or disable Flask debug mode.

* `SESSION_COOKIE_SECURE`: Whether the session cookie requires HTTPS to be sent by the browser. Defaults to `true`.

> ⚠️ If you access the app over **plain HTTP** (e.g. `http://server-ip:5000`, after [changing the default port binding](#remote-access), with no reverse proxy/TLS in front of it), keep this default `true` and you will get a **"Bad Request: The CSRF session token is missing"** error when submitting forms, because browsers refuse to send secure cookies over an unencrypted connection. Set `SESSION_COOKIE_SECURE=false` in your `.env` to fix it in that case. Only disable it if you understand the security trade-off (the session cookie will then be sent unencrypted) — prefer adding HTTPS via a reverse proxy instead when possible.

---

## ⚠️ Security & Access Warning

> ❗ **Warning:** This application **does not implement** any kind of authentication or login mechanism.

Anyone with access to the application's URL will be able to view and control all configured servers. **There is no user authentication or permission control.**

For this reason, **it is strongly discouraged to expose the application directly to the internet without additional protection**.
It is highly recommended to use an access control layer such as **Cloudflare Zero Trust Access**, a reverse proxy with authentication, a VPN, or another secure network gateway.

> 🔒 In production environments, securing access is essential to prevent unauthorized usage or potential harm to your infrastructure.

### Remote access

The compose example publishes the port as `127.0.0.1:5000:5000`. A plain `5000:5000` would listen on all network interfaces, letting anyone who can reach the host control your servers through the stored Hetzner API tokens.

To reach the app from other devices, keep the loopback binding and put one of these in front of it:

* **Reverse proxy with authentication** (Nginx, Caddy, Traefik...) running on the host and forwarding to `http://127.0.0.1:5000`.
* **Cloudflare Tunnel protected by Zero Trust Access**, with `cloudflared` running on the host. The tunnel alone does not add a login: configure an Access policy too.
* **VPN** such as Tailscale: for example, `tailscale serve 5000` on the host shares the app over HTTPS within your tailnet only.
* **SSH tunnel**, for occasional access: `ssh -L 5000:127.0.0.1:5000 user@server-ip`, then open [http://localhost:5000](http://localhost:5000).

If the proxy or `cloudflared` runs in a container, `127.0.0.1` there is the container itself: attach it to the same Docker network as the app and forward to `http://web:5000` instead.

> ⬆️ **Upgrading?** If you used the old `5000:5000` mapping to open the app from another device, that stops working once you adopt the new one. Choose one of the options above.

---

## 🤝 Contributing

Contributions are welcome! Please open an issue to suggest improvements or report bugs. Pull requests are appreciated. 🙌✨

---

## 📄 License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details. 📜
