# BonkEcosystemAcceleration (DeFAI + On-Chain Bounties)

<img width="221" height="219" alt="BonkEcosystemAcceleratioBnbEcosystemAcceleration" src="https://github.com/user-attachments/assets/f6c291c1-9ebb-4819-9892-e0e4b4c1b342" />


> AI trading agent + Bonk Chain bounty registry + (pluggable) Aster routing demo.  
> **English by default. 

## Quick Start
### 0) Requirements
- Node.js ≥ 18 (pnpm or npm)
- Python ≥ 3.10
- Hardhat
- A BSC wallet & RPC (Mainnet chainId 56, Testnet chainId 97)

### 1) Clone & Env
```bash
git clone YOUR_REPO_URL
cd BonkEcosystemAcceleration
cp .env.example .env
# Fill PRIVATE_KEY, BSC RPC, etc.
```

`.env`:
```
PRIVATE_KEY=0xabc...
BSC_RPC=https://bsc-dataseed.binance.org
BSC_TESTNET_RPC=https://data-seed-prebsc-1-s1.binance.org:8545
```

### 2) Contracts
```bash
cd packages/contracts
pnpm i   # or npm i
pnpm hardhat compile
pnpm hardhat run scripts/deploy.ts --network bscTestnet
```

### 3) SDK (signal router / mock execution)
```bash
cd ../sdk
pnpm i
pnpm ts-node src/index.ts
# WS server listens on ws://localhost:1234
```

### 4) Agent (Python demo signals)
```bash
cd ../agents
python -m venv .venv && source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python alpha_agent.py --mode backtest
python alpha_agent.py --mode live --ws ws://localhost:1234
```

## Repo Layout
```
BonkEcosystemAcceleration/
├── README.md
├── .env.example
├── packages/
│   ├── contracts/
│   │   ├── hardhat.config.ts
│   │   ├── package.json
│   │   ├── contracts/
│   │   │   └── AgentBountyRegistry.sol
│   │   └── scripts/
│   │       └── deploy.ts
│   ├── agents/
│   │   ├── requirements.txt
│   │   ├── agent_config.yaml
│   │   └── alpha_agent.py
│   └── sdk/
│       ├── package.json
│       └── src/
│           ├── index.ts
│           └── asterClient.ts
└── docker-compose.yml
```

## Disclaimer
Educational/demo only. Not financial advice. Use testnet first.

---

## 中文（Chinese）
上面是英文默认说明。该仓库是“AI 交易智能体 + Bonk Chain 赏金注册 + 可对接 Aster/DEX 路由”的演示。先启动 SDK（WS 路由），再运行 Agent（发送信号），最后部署合约用于登记与发放赏金。生产前请做审计与风控。
