"""Factory classes for creating agents and sessions."""

from livekit.agents import AgentSession, room_io
from livekit.plugins import deepgram, groq, noise_cancellation
from livekit.plugins.turn_detector.multilingual import MultilingualModel


class SessionFactory:
    """Creates and configures voice agent sessions with audio processing."""

    def __init__(self, vad):
        """Initialize session factory with VAD instance.

        Args:
            vad: Voice Activity Detection instance
        """
        self.vad = vad
        self.room_options = room_io.RoomOptions(
            audio_input=room_io.AudioInputOptions(
                noise_cancellation=noise_cancellation.BVC()
            )
        )

    def create_session(self) -> AgentSession:
        """Create a fully configured voice agent session."""
        return AgentSession(
            llm=groq.LLM(model="llama-3.3-70b-versatile", parallel_tool_calls=False),
            stt=deepgram.STT(model="nova-3", language="multi"),
            tts=deepgram.TTS(model="aura-2-helena-en"),
            vad=self.vad,
            turn_detection=MultilingualModel(),
            min_endpointing_delay=2.0,
            max_endpointing_delay=5.0,
            tts_text_transforms=["filter_markdown", "filter_emoji"],
        )
