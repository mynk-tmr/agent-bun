import { Hono } from "hono";

const livekitRouter = new Hono();

livekitRouter.post("/getConnectionDetails", async (c) => {
    try {
        const body = await c.req.json();
        return c.json({ success: true, data: body });
    } catch {
        return c.json({ error: "Failed to get connection details" }, 500);
    }
});

export { livekitRouter };
