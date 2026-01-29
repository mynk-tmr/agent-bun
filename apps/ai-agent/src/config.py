import logging

from dotenv import load_dotenv
from livekit.agents import AgentServer

load_dotenv(dotenv_path='.env')

logger = logging.getLogger("agent")
logger.setLevel(logging.INFO)

# set livekit logs to warning to reduce noise on console
for logger_name in ["livekit", "livekit.rtc", "livekit.agents", "livekit.plugins"]:
    logging.getLogger(logger_name).setLevel(logging.WARNING)

server = AgentServer(
    initialize_process_timeout=60.0,
)
