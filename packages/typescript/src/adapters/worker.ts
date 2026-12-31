import { createConfig, handleRequest, ModelsCache } from "../core.js";

export type WorkerEnv = Record<string, unknown>;

const cache = new ModelsCache(128);

export default {
  async fetch(request: Request, env: WorkerEnv): Promise<Response> {
    const stringEnv: Record<string, string | undefined> = {};
    for (const [k, v] of Object.entries(env ?? {})) {
      if (typeof v === "string") stringEnv[k] = v;
    }
    const config = createConfig({ env: stringEnv });
    return handleRequest(request, config, cache);
  },
};
