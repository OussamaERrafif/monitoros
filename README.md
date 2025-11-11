# MonitorOs — AI-Powered System Monitor

A **Text User Interface (TUI)** system monitor with an **OpenAI-powered** command assistant. Think `htop` + `glances` + ChatGPT in your terminal!

## 🌟 Features

### 📊 **Dual Interface Modes**
- **TUI Mode**: Real-time dashboard with live-updating panels
  - CPU, Memory, Network, Disk I/O monitoring
  - Top processes table with sorting
  - AI command input integrated into the dashboard
  - Keyboard shortcuts for quick actions
  
- **CLI Mode**: Simple command-line interface
  - Quick system snapshot
  - Interactive AI assistant
  - Natural language process management

### 🤖 **AI-Powered Assistant**
- Natural language command parsing via OpenAI GPT-4o-mini
- Ask questions like:
  - "What is chrome.exe for?"
  - "Show me the top 5 memory hogs"
  - "Which processes are using CPU?"
- Intelligent fallback to pattern-based parsing
- Loading animations while AI thinks

### 📈 **Real-Time Monitoring**
- **System**: CPU usage, memory, uptime
- **Network**: Bandwidth per interface, total sent/received, active connections
- **Disk**: I/O rates per disk, disk usage by partition
- **Processes**: Top CPU/memory consumers with color-coded warnings

### 🚨 **Alert System**
- Configurable thresholds for CPU, memory, disk
- Warning and critical severity levels
- Alert history tracking
- Callback system for custom notifications

### 🎨 **Rich UI**
- Color-coded metrics (green=good, yellow=warning, red=critical)
- Live sparklines and graphs
- Responsive layout
- Emoji indicators for quick status check

## 🚀 Quick Start

### Installation

1. **Clone and navigate**:
```powershell
cd MonitorOs
```

2. **Install dependencies**:
```powershell
pip install -r requirements.txt
```

3. **Configure OpenAI** (edit `.env`):
```properties
AI_BACKEND=openai
OPENAI_API_KEY=your-api-key-here
OPENAI_MODEL=gpt-4o-mini
```

### Running

**Easy way** - Use the launcher:
```powershell
python launcher.py
```
Then choose:
- `1` for TUI Mode (live dashboard)
- `2` for CLI Mode (simple interface)

**Direct launch**:
```powershell
# TUI Mode
python -m ui.dashboard

# CLI Mode
python main.py
```

## 🎮 TUI Mode Controls

| Key | Action |
|-----|--------|
| `c` | Sort processes by CPU |
| `m` | Sort processes by Memory |
| `r` | Force refresh all panels |
| `q` | Quit application |
| Type in AI input box | Ask AI anything |

## 💬 AI Command Examples

### CLI Mode
```
AI> what are these processes?
AI> show me top 5 memory hogs
AI> which processes are using the most CPU?
AI> what is code.exe for?
AI> kill pid 1234
AI> help
```

### TUI Mode
Type in the AI input box at the bottom:
- "what is chrome.exe?"
- "show top 10 CPU processes"
- "explain what explorer.exe does"

## 📁 Project Structure

```
MonitorOs/
├── launcher.py           # Main entry point - choose CLI or TUI
├── main.py              # CLI mode implementation
├── test_openai.py       # Test OpenAI integration
├── .env                 # Configuration (API keys, settings)
├── requirements.txt     # Python dependencies
│
├── system/              # System monitoring modules
│   ├── stats.py        # CPU, memory, process stats
│   ├── commands.py     # Process management
│   ├── network.py      # Network monitoring & bandwidth
│   ├── disk.py         # Disk I/O monitoring
│   └── alerts.py       # Alert system & thresholds
│
├── ai/                  # AI integration
│   ├── __init__.py     # Parser factory
│   ├── parser.py       # Fallback pattern-based parser
│   └── openai_client.py # OpenAI GPT integration
│
├── ui/                  # User interface
│   └── dashboard.py    # Textual TUI dashboard
│
├── config/              # Configuration files
│   ├── layouts.json    # Saved dashboard layouts
│   └── settings.py     # App settings
│
└── utils/               # Utilities
    └── formatting.py   # Formatting helpers
```

## 🔧 Configuration

### Environment Variables (`.env`)

```properties
# AI Backend
AI_BACKEND=openai          # Options: openai, pattern
OPENAI_API_KEY=sk-...      # Your OpenAI API key
OPENAI_MODEL=gpt-4o-mini   # Model to use

# Optional: Ollama (future support)
OLLAMA_HOST=http://localhost:11434
OLLAMA_MODEL=llama2

# Dashboard Settings
REFRESH_RATE=1.0           # Seconds between updates
DEFAULT_THEME=dark         # UI theme
```

### Alert Thresholds

Edit thresholds programmatically:
```python
from system.alerts import AlertManager

manager = AlertManager()
manager.set_threshold('cpu', warning=70, critical=90)
manager.set_threshold('memory', warning=80, critical=95)
manager.set_threshold('disk', warning=85, critical=95)
```

## 🛠️ Advanced Features

### Process Filtering
In TUI mode, processes automatically filter as you type queries.

### Network Monitoring
Track bandwidth per interface, see active connections, monitor data sent/received.

### Disk I/O Tracking
Real-time read/write rates for each disk, partition usage monitoring.

### Command History
CLI mode maintains command history (use Up/Down arrows in future versions).

### Layout Persistence
Save and load custom dashboard layouts (coming soon).

## 🧪 Testing

Test OpenAI connection:
```powershell
python test_openai.py
```

## 📝 Requirements

- Python 3.8+
- Windows/Linux/macOS
- OpenAI API key (or use pattern mode)

## 🤝 Contributing

Ideas for contributions:
- Add Ollama support for local LLM
- Implement layout save/load
- Add more system metrics (GPU, sensors, etc.)
- Remote monitoring via SSH
- Export reports to CSV/JSON
- Docker stats integration

## 📄 License

MIT License - feel free to use and modify!

## 🙏 Acknowledgments

Built with:
- [psutil](https://github.com/giampaolo/psutil) - System monitoring
- [rich](https://github.com/Textualize/rich) - Terminal formatting
- [textual](https://github.com/Textualize/textual) - TUI framework
- [OpenAI](https://openai.com) - AI assistant
# 🖥️ TUI OS Monitor with AI Command Assistant

A powerful Text User Interface (TUI) system monitor that combines real-time system statistics with AI-powered natural language command processing.

## ✨ Features

- 📊 **Multi-Pane Dashboard** - Live CPU, memory, network, and process monitoring
- 🤖 **AI Command Assistant** - Natural language queries and system control
- 📈 **Interactive Graphs** - Unicode sparklines and real-time charts
- 💾 **Layout Persistence** - Save and load custom dashboard configurations
- 🎨 **Customizable Themes** - Multiple color schemes and layouts

## 🚀 Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Run the monitor
python main.py
```

## 🎯 Example Commands

```
AI> find processes over 10% CPU
AI> show network usage for Chrome
AI> sort processes by memory
AI> what is my CPU usage?
```

## 📁 Project Structure

```
MonitorOs/
├── main.py               # Entry point
├── ui/                   # Textual UI components
│   ├── dashboard.py
│   └── panes/
├── system/
│   ├── stats.py          # psutil helpers
│   └── commands.py       # System actions
├── ai/
│   ├── parser.py         # NLP → structured intent
│   └── clients/          # AI service integrations
├── config/
│   ├── layouts.json
│   └── settings.json
└── utils/
    └── formatting.py
```

## 🧠 AI Integration

Supports multiple AI backends:
- OpenAI GPT models
- Local Ollama models
- Fallback pattern matching

## 📝 License

MIT License
