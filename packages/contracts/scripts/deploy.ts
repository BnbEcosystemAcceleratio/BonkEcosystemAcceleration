import { ethers } from "hardhat";

async function main() {
  const F = await ethers.getContractFactory("AgentBountyRegistry");
  const c = await F.deploy();
  await c.waitForDeployment();
  console.log("AgentBountyRegistry deployed:", await c.getAddress());
}

main().catch((e) => { console.error(e); process.exit(1); });
