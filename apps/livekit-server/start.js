await Bun.$`./livekit-server.exe --config config.yaml`.catch(() => {
    console.error(
        "livekit-server.exe not found. Place it inside livekit-server folder",
    );
});
