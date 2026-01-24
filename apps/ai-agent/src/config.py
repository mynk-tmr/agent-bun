import logging

from dotenv import load_dotenv
from livekit.agents import AgentServer

load_dotenv(dotenv_path='.env')

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("agent")

server = AgentServer(
    initialize_process_timeout=60.0,
)
