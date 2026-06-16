# 🚀 Roblox Craftmind Agents (v2.0 ADVANCED)
**Author: SuperInstance Fleet Team**
**GitHub: https://github.com/SuperInstance/roblox-craftmind-agents**

## 🎯 Core Purpose
Production-grade, self-improving Lua agent framework for Roblox with:
- **Voice-controlled foreman integration** (STT/TTS for bidirectional voice commands)
- **On-the-fly asset generation** (custom skins, sound effects, and game assets via GPU)
- **Token-optimized self-improvement loops** (auto-prune unused code, cache frequent workflows)
- **Full SuperInstance Fleet integration** (Loom orchestration, vector index, GPU simulation)

---
## ✨ New Advanced Features

### 1. 🎤 Foreman STT/TTS Control
Full bidirectional voice integration:
- Real-time speech-to-text command listening from your foreman agent
- Text-to-speech status updates sent back to your foreman
- Native voice command handling for fleet sync, asset generation, and task control

### 2. 🎨 On-the-Fly Asset Generation
Auto-generate custom game assets in real-time:
- GPU accelerated texture/skin generation via your local RTX 4050 cluster
- Auto-generated sound effects and game assets
- Replicated cache for fast asset reuse across all agents
- Fallback assets for offline use

### 3. 🧠 Optimized Self-Improvement Loop
Advanced token-saving logic:
- Auto-prune expired cache entries to reduce memory usage
- Auto-remove redundant task steps to cut token costs
- Auto-cap workflow token usage to stay within your budget
- Fleet vector index integration for persistent plan caching

### 4. 🔗 Full SuperInstance Fleet Integration
Seamless connection to your existing stack:
- Loom orchestration layer for fleet-wide task sync
- SuperInstance fleet vector index for semantic plan search
- RTX 4050 GPU accelerated pre-execution simulation
- Agent caching layer for low-latency state updates

---
## 🚀 Quick Start

### Basic Installation
```lua
local CraftmindAgent = require(script.Parent.init)

-- Initialize agent with voice control and asset generation
local agent = CraftmindAgent.new({
    agentId = "my-roblox-agent-1",
    targetTask = "Build a desert village with 10 houses",
    foremanVoice = true,
    tokenBudget = 10000
})

-- Start agent and voice listening	ag: agent:startListening()
agent:runTaskLoop()
```

### Advanced Configuration
```lua
local agent = CraftmindAgent.new({
    agentId = "my-custom-agent",
    targetTask = "Automate farm harvesting",
    foremanVoice = true,
    tokenBudget = 5000,
    maxSimulationTrials = 10000,
    vectorIndex = "https://fleet-vector-api.casey-digennaro.workers.dev",
    loomOrchestrator = "wss://loom-orchestrator.casey-digennaro.workers.dev",
    gpuSimService = "http://localhost:8080",
    assetGenService = "http://localhost:8081"
})
```

---
## 📡 Command Line API

### Voice Commands
You can control your agents entirely via voice:
- `"Sync fleet"`: Sync with Loom orchestration layer
- `"Generate assets"`: Generate new game assets
- `"Stop all tasks"`: Halt all running agent tasks
- Any natural language task: `"Build a medieval castle"`

### Core Methods
- `agent:runTaskLoop()`: Start the agent's self-improving task loop
- `agent:stopAllTasks()`: Halt all running tasks and stop voice listening
- `agent:startListening()`: Start listening for foreman voice commands
- `agent:stopListening()`: Stop listening for voice commands
- `agent:sendForemanTTS(text)`: Send a text-to-speech message to the foreman

---
## 📊 Fleet Integration

All agent data is automatically synced to your SuperInstance fleet:
- Task plans are cached in the fleet vector index for fast reuse
- Simulation results are sent to your RTX 4050 GPU cluster for validation
- Agent state is synced with the Loom orchestration layer for cross-agent coordination

---
## 📝 Changelog
**v2.0.0 (2026-06-16)**: Added STT/TTS foreman control, on-the-fly asset generation, optimized self-improvement loops, full fleet integration
**v1.0.0 (2026-06-16)**: Initial core agent framework
