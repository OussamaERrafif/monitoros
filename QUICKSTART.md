# 🚀 MonitorOs Quick Start Guide

## 🎯 What You Can Do Now

MonitorOs has **two modes** with tons of features:

### 🖥️ **TUI Mode** (Recommended)
Real-time dashboard with live panels - like a cockpit for your system!

**Features:**
- ⚡ Live CPU, Memory, Network, Disk monitoring
- 📊 Auto-updating process table
- 🤖 AI assistant integrated into dashboard
- ⌨️ Keyboard shortcuts (c=CPU sort, m=Memory sort, r=refresh, q=quit)
- 🎨 Color-coded warnings (green/yellow/red)
- 🚨 Visual alerts when thresholds exceeded

### 💻 **CLI Mode**
Simple command-line interface - quick and lightweight!

**Features:**
- 📸 Quick system snapshot
- 💬 Interactive AI chat
- 🔒 Safe process management with confirmations
- 🎯 Loading animations while AI thinks

---

## 🏃 Running the App

### **Easy Way** (Recommended)
```powershell
python launcher.py
```
Then choose:
- Type `1` → TUI Mode (live dashboard)
- Type `2` → CLI Mode (simple chat)
- Type `3` → Exit

### **Direct Launch**
```powershell
# TUI Mode - Live Dashboard
python -m ui.dashboard

# CLI Mode - AI Chat
python main.py
```

---

## 💬 Example Conversations

### 🎤 Natural Language Queries

**About Processes:**
```
AI> what are these processes?
AI> what is code.exe for?
AI> explain chrome.exe
AI> what does explorer.exe do?
```
→ Get AI explanations of what processes are for

**Finding Resource Hogs:**
```
AI> which processes are using the most CPU?
AI> show me top 5 memory hogs
AI> what's eating my RAM?
AI> find the 3 most CPU-intensive processes
AI> show processes using more than 10% memory
```
→ Get sorted lists with real data

**System Overview:**
```
AI> what's my system status?
AI> show me an overview
AI> how's my computer doing?
```
→ See CPU, memory, and top processes

**Managing Processes** (CLI mode only):
```
AI> kill pid 1234
AI> terminate process 5678
AI> kill the top 2 memory hogs
```
→ Safely kill processes (with confirmation)

**Getting Help:**
```
AI> help
AI> what can you do?
AI> how does this work?
```
→ See available commands

---

## ⌨️ TUI Mode Keyboard Shortcuts

| Key | Action |
|-----|--------|
| `c` | Sort processes by **CPU** usage |
| `m` | Sort processes by **Memory** usage |
| `r` | **Refresh** all panels |
| `q` | **Quit** the dashboard |
| `Tab` | Move between widgets |
| Type in AI box | Ask AI anything! |

---
