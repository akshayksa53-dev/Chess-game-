♜ Agent White vs Agent Black: Chess Game

An advanced Chess game system where two AI agents play chess against each other using AutoGen and Ollama (phi3:mini) in a Streamlit app. It is built with robust move validation and game state management.

## Features

### Multi-Agent Architecture
- **Player White**: AI-powered strategic decision maker
- **Player Black**: AI-powered tactical opponent
- **Board Proxy**: Validation agent for move legality and game state

### Lightweight Local AI
- Uses **phi3:mini** model via Ollama (~2GB RAM)
- No API keys or cloud costs
- Runs entirely locally on your machine

### Safety & Validation
- Robust move verification system
- Illegal move prevention
- Real-time board state monitoring
- Secure game progression control

### Strategic Gameplay
- AI-powered position evaluation
- Deep tactical analysis
- Dynamic strategy adaptation
- Complete chess ruleset implementation

## How to Get Started

### 1. Install Ollama
Download and install Ollama from [ollama.com](https://ollama.com), then pull the model:
```bash
ollama pull phi3:mini
```

### 2. Clone the GitHub repository
```bash
git clone https://github.com/Shubhamsaboo/awesome-llm-apps.git
cd ai_agent_tutorials/ai_chess_game
```

### 3. Install the required dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the Streamlit App
```bash
streamlit run ai_chess_agent.py
```

## Configuration

You can adjust the following in the sidebar:
- **Turns to play**: Number of moves per agent (1-15)
- The app uses `phi3:mini` via Ollama at `http://localhost:11434/v1`
