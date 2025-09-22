import WebSocket, { WebSocketServer } from "ws";
import dotenv from "dotenv";
import { AsterClient, PlaceOrderReq } from "./asterClient.js";
dotenv.config();

const PORT = 1234;
const client = new AsterClient(process.env.BSC_RPC || "", process.env.PRIVATE_KEY || "");

const wss = new WebSocketServer({ port: PORT });
console.log(`[SDK] WS listening on ws://localhost:${PORT}`);

wss.on("connection", (sock) => {
  sock.on("message", async (raw) => {
    try {
      const msg = JSON.parse(raw.toString());
      if (msg.type === "signal") {
        const size = Math.min(msg.risk?.max_position_usdt ?? 50, 200);
        if (msg.side === "FLAT") return;
        const order: PlaceOrderReq = {
          symbol: msg.symbol,
          side: msg.side,
          sizeUSDT: size,
          slPct: msg.risk?.stop_loss_pct ?? 0.01,
          tpPct: msg.risk?.take_profit_pct ?? 0.02
        };
        const res = await client.placeOrder(order);
        console.log(`[SDK] order ${res.status} tx=${res.tx} side=${order.side} size=${order.sizeUSDT}`);
      }
    } catch (e) {
      console.error("bad message", e);
    }
  });
});
