#!/usr/bin/env python3

try:
    from app import app
    print("✅ Flask app imported successfully")
    
    print("🚀 Starting Flask server...")
    app.run(host='127.0.0.1', port=5000, debug=False)
    
except Exception as e:
    print(f"❌ Error starting server: {e}")
    import traceback
    traceback.print_exc()
