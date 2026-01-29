import logging
from pathlib import Path

from dotenv import load_dotenv
from livekit.agents import AgentServer

load_dotenv(dotenv_path='.env')

# Configure logging to file and console
LOG_FILE = Path(__file__).parent.parent / "agent.log"
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE, mode="a"),
        logging.StreamHandler(),
    ],
)

logger = logging.getLogger("agent")

# Suppress noisy livekit core logs but keep plugin logs (TTS/STT) visible
for logger_name in ["livekit", "livekit.rtc"]:
    logging.getLogger(logger_name).setLevel(logging.WARNING)

server = AgentServer(
    initialize_process_timeout=60.0,
)
