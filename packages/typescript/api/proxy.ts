import handler from "../dist/adapters/vercel.js";

export const config = {
  runtime: "edge",
};

export default handler;
