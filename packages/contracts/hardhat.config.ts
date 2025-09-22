import { HardhatUserConfig } from "hardhat/config";
import "@nomicfoundation/hardhat-toolbox";
import * as dotenv from "dotenv";
dotenv.config();

const PRIVATE_KEY = process.env.PRIVATE_KEY || "";
const BSC_RPC = process.env.BSC_RPC || "https://bsc-dataseed.binance.org";
const BSC_TESTNET_RPC = process.env.BSC_TESTNET_RPC || "https://data-seed-prebsc-1-s1.binance.org:8545";

const config: HardhatUserConfig = {
  solidity: "0.8.23",
  networks: {
    bsc: { url: BSC_RPC, chainId: 56, accounts: PRIVATE_KEY ? [PRIVATE_KEY] : [] },
    bscTestnet: { url: BSC_TESTNET_RPC, chainId: 97, accounts: PRIVATE_KEY ? [PRIVATE_KEY] : [] }
  }
};
export default config;
