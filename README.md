# apexliqradar-mcp

Zero-dependency MCP client + CLI for **ApexLiqRadar** (`https://apexliqradar.com`, suite `v31.8.147`): real-time **26-chain EVM DeFi liquidation intelligence** covering **5.64M+ active DeFi borrower accounts** across **163 live lending markets** (2,606 indexed reserves across Aave V3/V4, Morpho Blue, Compound V3, Moonwell, Venus, Benqi, Mendi, LayerBank, Fluid, Euler V2, Silo V2, and Dolomite), instant free wallet risk checks, ETH/BTC protocol cliff previews, anonymized historical loan-decay trajectories, pre-scrubbed dead-loan blocklists, stateless 85/15 atomic flash router compilation, and pay-per-call x402 Base USDC calldata & bounded Active Watchlist packs.

## Zero-Friction Quickstart (Remote Streamable-HTTP MCP + Direct GitHub, Zero PyPI)

- **Remote Streamable-HTTP MCP (`npx`, zero install — recommended):**
  ```bash
  npx -y mcp-remote https://apexliqradar.com/api/mcp
  ```
- **Local stdio MCP directly from GitHub (`uvx`, zero PyPI required):**
  ```bash
  uvx --from git+https://github.com/apexliqradar/apexliqradar-mcp apexliqradar-mcp
  ```
- **Direct Python install from GitHub:**
  ```bash
  pip install git+https://github.com/apexliqradar/apexliqradar-mcp
  ```
- **CLI quick test (free `$0.00` tools):**
  ```bash
  apexliqradar-mcp wallet_risk address=0x0000000000000000000000000000000000000001
  apexliqradar-mcp cliff_preview
  apexliqradar-mcp loan_decay_preview
  ```

## Included Tools (23)

- **Free `$0.00` Magnet Tools:** `summary`, `demo`, `wallet_risk`, `cliff_preview`, `loan_decay_preview`, `preview_calldata` (offline)
- **Paid x402 V2 Base USDC Tools (synced from `web_config.PRICING_TIERS`):** `scout` ($0.02), `scout100` ($0.05), `divergence` ($0.05), `heatmap` ($0.05), `squeeze` ($0.05), `profile` ($0.25), `deadlist` ($0.25), `calldata` ($0.10 Top-10 / $0.50 Top-50, excluded from 2X Flash Sale + stateless 85/15 flash router compilation), `shock` ($0.25 1-chain / $1.00 all-chain in-RAM 5.64M+ book simulator), `unmask` ($0.09-$2.99 4h packs; $0.99 5-unmask card starter pack)

## Coverage & Discovery Manifests

- **Active EVM Chains (26):** Base, Optimism, Arbitrum One, Ethereum L1, Polygon PoS, Avalanche C-Chain, BNB Smart Chain, Gnosis Chain, Scroll, Linea, Sonic, Celo, zkSync Era, Mantle, Metis Andromeda, Soneium, Arc, Hyperliquid L1, Ink, Katana, Monad, Plasma, Robinhood Chain, Stable, Tempo, World Chain
- **Live Lending Markets (163):** Aave V3/V4, Morpho Blue, Compound V3, Moonwell, Venus, Benqi, Mendi, LayerBank, Fluid, Euler V2, Silo V2, Dolomite
- `https://apexliqradar.com/.well-known/mcp.json`
- `https://apexliqradar.com/.well-known/glama.json`
- `https://apexliqradar.com/.well-known/agent-card.json`
- `https://apexliqradar.com/.well-known/x402.json`
- `https://apexliqradar.com/openapi.json`
- `https://apexliqradar.com/llms.txt`

Non-custodial software tooling: no keys stored; no transactions signed or sent.
