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

const VALID_AGENTS = ["frontdesk", "survey-execution"] as const;
type AgentName = (typeof VALID_AGENTS)[number];

livekitRouter.post("/dispatchAgent", async (c) => {
    try {
        const { roomName, agentName, metadata } = await c.req.json();

        if (!roomName) {
            return c.json({ error: "roomName is required" }, 400);
        }

        const agent: AgentName = agentName || "frontdesk";
        if (!VALID_AGENTS.includes(agent)) {
            return c.json(
                { error: `Invalid agent. Valid agents: ${VALID_AGENTS.join(", ")}` },
                400,
            );
        }

        const agentDispatchClient = new AgentDispatchClient(
            env.LIVEKIT_URL,
            env.LIVEKIT_API_KEY,
            env.LIVEKIT_API_SECRET,
        );

        const dispatch = await agentDispatchClient.createDispatch(roomName, agent, {
            metadata: metadata ? JSON.stringify(metadata) : undefined,
        });

        return c.json({ success: true, dispatch });
    } catch (error) {
        console.error("Failed to dispatch agent:", error);
        return c.json({ error: "Failed to dispatch agent" }, 500);
    }
});

export { livekitRouter };
