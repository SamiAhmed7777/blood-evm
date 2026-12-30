# Blood EVM
Standalone experimental Ethereum/EVM integration for Blood Crypto SDK, Blood
Wallet and Blood Explorer. Auto-detect EVM JSON-RPC independently of Bitcoin
UTXO RPC: obtain eth_chainId and genesis block hash, compare pinned registry
entries and additional chain identity evidence when necessary. Unknown
compatible EVM chains can be explored/read, never signed automatically.

Current executable offline reference: strict quantity/address parsing,
chain identity matching, ABI encoding of ERC-20 balanceOf(address), uint256
response decoding, canonical block-hash-anchored eth_call and eth_getCode request
construction, ERC-1271 ABI return decoding. Tests use synthetic chain evidence;
no real Ethereum registry, HTTP transport, deployed smart contract, signing,
or native Blood compiler acceptance yet. EIP-1898 block selectors require
provider support; unsupported anchors must fail, not silently downgrade.

Roadmap:
1. Native Blood RPC, ABI codecs, Keccak-256, EIP-55 validation, exact amounts,
   balances, receipts, event logs and ERC-20/721/1155 read operations.
2. Explicit reviewed EOA transaction construction and fee estimation with
   EIP-155/EIP-1559 chain replay protection, EIP-712 typed data, simulation and
   audited signer boundary. No blind signing or auto-send.
3. Actual ERC-4337 smart accounts: version-pinned EntryPoint and factory,
   validated chain/contract addresses, user operation estimation/simulation,
   nonces, userOp hash, explicit signer authorization and private bundler on
   a disposable local dev chain. ERC-1271 signature validation. No real assets
   or upgradeable/recovery/sponsorship claims before independent security tests.
4. Add independent EVM profiles such as Ethereum Classic, Polygon, BNB Chain,
   Arbitrum and Optimism when identity/feature tests pass. For unsupported
   protocols report missing adapter. Use local ephemeral dev chains, not
   mainnet node downloads. No paid RPCs, paid runners, or production deploy.

Reference source:
- https://eips.ethereum.org/EIPS/eip-695
- https://eips.ethereum.org/EIPS/eip-20
- https://eips.ethereum.org/EIPS/eip-1271
- https://eips.ethereum.org/EIPS/eip-4337
- https://eips.ethereum.org/EIPS/eip-1898
- https://geth.ethereum.org/docs/interacting-with-geth/rpc/ns-eth

Run from this standalone repo root with sibling SDK:
    PYTHONPATH=../blood-crypto-sdk:. python3 -m unittest discover -s tests -v

## Related projects
- [blood-crypto-sdk](https://github.com/SamiAhmed7777/blood-crypto-sdk)
- [blood-explorer](https://github.com/SamiAhmed7777/blood-explorer)
- [blood-wallet](https://github.com/SamiAhmed7777/blood-wallet)

The SDK now includes an Ethereum mainnet candidate fingerprint (chain ID 1
and full genesis hash), shared identity normalization, and a loopback-only
RPC dialect probe. Candidate profiles are not enabled wallets. Native ETH
balance requests use anchored read-only eth_getBalance; contract interactions
remain read-only references. More EVM networks will be reviewed individually.

## Native Blood read-only ABI and RPC

Install Blood 0.0.27, then run `blood check`, `blood lint`, and `blood test --engine vm` in this repository. The native `blood_evm` package exports exact unsigned 256-bit quantity and ABI word decoding via `std.bigint`, lowercase address validation, ERC-20 `balanceOf` calldata, canonical block-hash-anchored read-only requests, strict JSON-RPC response ID/error/duplicate validation, and ERC-1271 return decoding. The caller supplies the transport, chain identity and trusted block anchor. No floating point conversion, signing, sending, or fallback to `latest`. Verify the provider supports EIP-1898; the native library does not connect to a provider.

See [BLOOD-TEST-RESULTS.txt](BLOOD-TEST-RESULTS.txt) and examples in `lib.blood`. Native executable testing requires Clang; no live Ethereum, contract deployment or real assets were used.
