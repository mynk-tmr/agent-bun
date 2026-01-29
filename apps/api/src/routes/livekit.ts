import { Hono } from "hono";
import { AgentDispatchClient } from "livekit-server-sdk";
import { env } from "../env";

const livekitRouter = new Hono();

livekitRouter.post("/getConnectionDetails", async (c) => {
    try {
        const body = await c.req.json();
        return c.json({ success: true, data: body });
    } catch {
        return c.json({ error: "Failed to get connection details" }, 500);
    }
});

livekitRouter.post("/dispatchAgent", async (c) => {
    try {
        const { roomName, sessionType, template } = await c.req.json();

        if (!roomName) {
            return c.json({ error: "roomName is required" }, 400);
        }

        // Build metadata for agent routing
        const metadata = {
            session_type: sessionType || "survey_creation",
            template: template || null,
        };

        const agentDispatchClient = new AgentDispatchClient(
            env.LIVEKIT_URL,
            env.LIVEKIT_API_KEY,
            env.LIVEKIT_API_SECRET,
        );

        const dispatch = await agentDispatchClient.createDispatch(
            roomName,
            "survey-agent",
            {
                metadata: JSON.stringify(metadata),
            },
        );

        return c.json({ success: true, dispatch });
    } catch (error) {
        console.error("Failed to dispatch agent:", error);
        return c.json({ error: "Failed to dispatch agent" }, 500);
    }
});

export { livekitRouter };
