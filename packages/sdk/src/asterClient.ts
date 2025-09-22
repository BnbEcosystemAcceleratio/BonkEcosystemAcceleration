export type OrderSide = "LONG" | "SHORT";
export interface PlaceOrderReq {
  symbol: string;
  side: OrderSide;
  sizeUSDT: number;
  slPct?: number;
  tpPct?: number;
}
export interface Quote {
  symbol: string;
  bid: number;
  ask: number;
  ts: number;
}
export class AsterClient {
  constructor(private readonly rpc: string, private readonly pk: string) {}
  async getQuote(symbol: string): Promise<Quote> {
    const mid = 1 + Math.random()*0.01;
    return { symbol, bid: mid-0.0005, ask: mid+0.0005, ts: Date.now() };
  }
  async placeOrder(req: PlaceOrderReq): Promise<{ tx: string; status: "FILLED" | "REJECTED"; reason?: string }> {
    if (req.sizeUSDT <= 0) return { tx: "", status: "REJECTED", reason: "bad size" };
    const rand = crypto.getRandomValues(new Uint8Array(32));
    const tx = "0x" + Array.from(rand).map(b=>b.toString(16).padStart(2,"0")).join("");
    return { tx, status: "FILLED" };
  }
}
