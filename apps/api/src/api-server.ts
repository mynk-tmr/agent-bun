import { Hono } from "hono";
import { cors } from "hono/cors";
import { logger } from "hono/logger";
import { env } from "./env";
import { healthRouter } from "./routes/health";
import { livekitRouter } from "./routes/livekit";

export const app = new Hono()
    .use(logger())
    .basePath("/api")
    .use("/*", cors({ origin: "*" }))
    .route("/health", healthRouter)
    .route("/livekit", livekitRouter);

console.log("LIVEKIT_URL :", env.LIVEKIT_URL);

export default {
    port: 3000,
    fetch: app.fetch,
};
