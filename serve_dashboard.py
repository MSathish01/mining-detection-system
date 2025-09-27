#!/usr/bin/env python3
"""
Local Web Server for Mining Dashboard
Serves the mining dashboard on a local web server for easy viewing.
"""

import os
import sys
import webbrowser
from http.server import HTTPServer, SimpleHTTPRequestHandler
import threading
import time

class MiningDashboardHandler(SimpleHTTPRequestHandler):
    """Custom handler for serving mining dashboard files."""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory="outputs", **kwargs)
    
    def end_headers(self):
        # Add CORS headers for local development
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        super().end_headers()
    
    def log_message(self, format, *args):
        # Suppress default logging for cleaner output
        pass

def start_server(port=8080):
    """Start the web server."""
    try:
        # Change to the mining_prototype directory
        os.chdir(os.path.dirname(os.path.abspath(__file__)))
        
        # Check if dashboard exists
        dashboard_path = os.path.join("outputs", "mining_dashboard.html")
        if not os.path.exists(dashboard_path):
            print("Error: Mining dashboard not found!")
            print("Please run the mining detection pipeline first:")
            print("  python test_system.py")
            return False
        
        # Start server
        server = HTTPServer(('localhost', port), MiningDashboardHandler)
        
        print(f"Mining Dashboard Server Starting...")
        print(f"Dashboard URL: http://localhost:{port}/mining_dashboard.html")
        print(f"Serving files from: {os.path.abspath('outputs')}")
        print(f"Press Ctrl+C to stop the server")
        print("-" * 60)
        
        # Open browser automatically
        def open_browser():
            time.sleep(1)  # Wait for server to start
            webbrowser.open(f'http://localhost:{port}/mining_dashboard.html')
        
        browser_thread = threading.Thread(target=open_browser)
        browser_thread.daemon = True
        browser_thread.start()
        
        # Start serving
        server.serve_forever()
        
    except KeyboardInterrupt:
        print("\nServer stopped by user")
        server.shutdown()
        return True
    except OSError as e:
        if "Address already in use" in str(e):
            print(f"Port {port} is already in use. Trying port {port + 1}...")
            return start_server(port + 1)
        else:
            print(f"Error starting server: {e}")
            return False
    except Exception as e:
        print(f"Unexpected error: {e}")
        return False

def main():
    """Main execution function."""
    print("Mining Detection Dashboard Server")
    print("=" * 40)
    
    # Check if we're in the right directory
    if not os.path.exists("outputs"):
        print("Error: Please run this script from the mining_prototype directory")
        print("Current directory:", os.getcwd())
        sys.exit(1)
    
    # Get port from command line or use default
    port = 8080
    if len(sys.argv) > 1:
        try:
            port = int(sys.argv[1])
        except ValueError:
            print("Invalid port number. Using default port 8080.")
    
    # List available files
    output_files = [f for f in os.listdir("outputs") if f.endswith(('.html', '.pdf'))]
    if output_files:
        print("Available files:")
        for file in sorted(output_files):
            print(f"   - {file}")
        print()
    
    # Start server
    success = start_server(port)
    
    if success:
        print("Server stopped successfully")
    else:
        print("Server failed to start")
        sys.exit(1)

if __name__ == "__main__":
    main()