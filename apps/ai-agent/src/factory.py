from livekit.agents import Agent, AgentSession, room_io
from livekit.plugins import deepgram, groq, noise_cancellation
from livekit.plugins.turn_detector.multilingual import MultilingualModel


class SessionFactory:
    """Creates and configures voice agent sessions with audio processing."""

    def __init__(self, vad):
        self.vad = vad
        self.room_options = room_io.RoomOptions(
            audio_input=room_io.AudioInputOptions(
                noise_cancellation=noise_cancellation.BVC()
            )
        )

    def create_session(self) -> AgentSession:
        """
        Create a fully configured voice agent session.

        Pipeline: Audio -> VAD -> STT -> LLM -> TTS -> Audio
        """
        return AgentSession(
            llm=groq.LLM(model="llama-3.3-70b-versatile"),
            stt=deepgram.STT(model="nova-3", language="multi"),
            tts=deepgram.TTS(model="aura-2-helena-en"),
            vad=self.vad,
            turn_detection=MultilingualModel(),
            min_endpointing_delay=2.0,
            max_endpointing_delay=5.0,
        )


class AgentFactory:
    """Creates agent instances with configured behavior and instructions."""

    def create(self, instructions: str) -> Agent:
        """Create an agent instance with a prompt."""
        return Agent(instructions=instructions.strip())
