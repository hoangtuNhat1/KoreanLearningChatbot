import os
import sys
import logging
import threading
from http.server import SimpleHTTPRequestHandler, HTTPServer
from telegram.ext import ApplicationBuilder

import config
from bot.handlers import get_handlers

# Configure Logging
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=getattr(logging, config.LOG_LEVEL.upper(), logging.INFO)
)
logger = logging.getLogger(__name__)

def main() -> None:
    """Start the bot."""
    if not config.TELEGRAM_BOT_TOKEN:
        logger.error("TELEGRAM_BOT_TOKEN is not configured. Exiting program.")
        sys.exit(1)

    # Start a dummy HTTP server on the port Render/Cloud hosting expects
    port_str = os.environ.get("PORT")
    if port_str:
        logger.info(f"PORT environment variable detected: {port_str}. Starting dummy web server...")
        try:
            port = int(port_str)
            class HealthCheckHandler(SimpleHTTPRequestHandler):
                def do_GET(self):
                    self.send_response(200)
                    self.send_header("Content-Type", "text/plain")
                    self.end_headers()
                    self.wfile.write(b"OK")
                def log_message(self, format, *args):
                    pass # Suppress logs for keep-alive request spamming
            def run_server():
                server = HTTPServer(("0.0.0.0", port), HealthCheckHandler)
                server.serve_forever()
            thread = threading.Thread(target=run_server, daemon=True)
            thread.start()
            logger.info(f"Dummy healthcheck web server started on port {port}")
        except Exception as e:
            logger.error(f"Failed to start dummy web server: {e}")
        
    logger.info("Initializing Telegram Bot...")
    
    # Build python-telegram-bot application
    application = ApplicationBuilder().token(config.TELEGRAM_BOT_TOKEN).build()
    
    # Register handlers
    handlers = get_handlers()
    for handler in handlers:
        application.add_handler(handler)
        
    logger.info("Bot started successfully. Listening for commands/messages...")
    
    # Run the bot until user presses Ctrl-C
    application.run_polling()

if __name__ == "__main__":
    main()
