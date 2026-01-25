# Intelligent Google Drive MCP

Transform your AI agent from a simple file explorer into an autonomous **Google Drive Power-User**.

This MCP (Model Context Protocol) server provides standard Google Drive access but adds a layer of **Autonomous Intelligence**, **Path Healing**, and **Dynamic Capability Discovery**.

## 🚀 Key Features

- **The Forge**: Empower your agent to write and execute its own Python scripts ("Skills") to solve complex multi-step tasks.
- **Self-Healing Path Resolution**: No more hunting for File IDs. Use `/Projects/2026/Budget` and let the MCP resolve and heal the path.
- **Autonomous Recovery**: The server intercepts 404 errors and provides smart recovery suggestions to the agent.
- **Audit Transparency**: A built-in audit log tracks every autonomous action, skill creation, and recovery.

## 🛠 Installation

### 1. Prerequisites
- Python 3.10+
- A Google Cloud Project with the Drive API enabled.
- `credentials.json` from Google Cloud Console.

### 2. Setup
```bash
git clone https://github.com/your-username/intelligent-gdrive-mcp
cd intelligent-gdrive-mcp
pip install -r requirements.txt
```

### 3. Configuration
Add the server to your Antigravity (or other MCP host) config:

```json
"google-drive": {
  "command": "python",
  "args": ["/path/to/server.py"],
  "env": {
    "GOOGLE_DRIVE_CREDENTIALS": "/path/to/credentials.json"
  }
}
```

## 🧠 The "Skills" System
This MCP implements the [Agent Skills](https://agentskills.io) standard. Skills are stored in the `/skills` directory.

- **`list_skills`**: Let the agent discover what it can do.
- **`create_skill`**: Give the agent the power to build its own tools.
- **`run_skill`**: Execute dynamic logic with full Drive API access.

## 🤝 Contributing
We love contributions! Please see `CONTRIBUTING.md` for guidelines on how to add new core skills or improve the autonomous reasoning engine.

## ⚖️ License
MIT License.
