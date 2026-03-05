# Production Flask App Entry Point
# This is the main application file for deployment platforms like Heroku, Railway, etc.

import os
from server import app

if __name__ == "__main__":
    # Get port from environment variable for deployment platforms
    port = int(os.environ.get("PORT", 5001))
    
    # Run the app in production mode
    app.run(
        host='0.0.0.0',
        port=port,
        debug=False  # Important: Turn off debug mode in production
    )