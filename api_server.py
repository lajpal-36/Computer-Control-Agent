from flask import Flask, request, jsonify
from flask_cors import CORS
import sys
import os

# Add the current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    # Import the agent
    from agent import ComputerControlAgent
    agent = ComputerControlAgent()
    print("✅ Agent loaded successfully")
except Exception as e:
    print(f"❌ Error loading agent: {e}")
    agent = None

app = Flask(__name__)
CORS(app)  # Enable CORS for frontend

@app.route('/execute', methods=['POST'])
def execute_command():
    if agent is None:
        return jsonify({'error': 'Agent not initialized'}), 500
    
    try:
        data = request.json
        command = data.get('command', '')
        
        if not command:
            return jsonify({'error': 'No command provided'}), 400
        
        result = agent.execute_command(command)
        return jsonify({'result': result})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'running', 'agent_loaded': agent is not None})

if __name__ == '__main__':
    print("="*60)
    print("🚀 Starting Computer Control Agent API Server...")
    print("="*60)
    print("📡 Frontend can connect to: http://localhost:5000")
    print("🤖 Agent is ready to receive commands!")
    print("\n⚠️  Keep this terminal open while using the frontend")
    print("\nPress Ctrl+C to stop the server\n")
    try:
        app.run(debug=True, port=5000, use_reloader=False)
    except Exception as e:
        print(f"\n❌ Server error: {e}")
