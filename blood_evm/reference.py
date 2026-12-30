"""Offline EVM read-only RPC/ABI reference. No signer or network transport."""
from dataclasses import dataclass
import re
from blood_crypto_sdk.core import ExplorerError

MAX_UINT256 = (1 << 256) - 1

def quantity(value):
    if not isinstance(value, str) or not re.fullmatch(r"0x(?:0|[1-9a-f][0-9a-f]{0,63})", value):
        raise ExplorerError(400, "invalid canonical uint256 quantity")
    return int(value, 16)

def address(value):
    # Lowercase canonical input only; no false claim of EIP-55 verification.
    if not isinstance(value, str) or not re.fullmatch(r"0x[0-9a-f]{40}", value):
        raise ExplorerError(400, "address must be canonical lowercase hex")
    return value

def block_hash(value):
    if not isinstance(value, str) or not re.fullmatch(r"0x[0-9a-f]{64}", value):
        raise ExplorerError(400, "invalid block hash")
    return value

@dataclass(frozen=True)
class ChainEvidence:
    chain_id: int
    genesis_hash: str

@dataclass(frozen=True)
class Profile:
    name: str
    evidence: ChainEvidence

def discover(chain_id, genesis, profiles):
    evidence = ChainEvidence(quantity(chain_id), block_hash(genesis))
    names = {p.name for p in profiles if p.evidence == evidence}
    if len(names) == 1:
        return next(iter(names)), evidence
    return "Unknown EVM chain", evidence

def balance_of_calldata(owner):
    return "0x70a08231" + "0"*24 + address(owner)[2:]

def decode_uint256_word(data):
    if not isinstance(data, str) or not re.fullmatch(r"0x[0-9a-f]{64}", data):
        raise ExplorerError(503, "invalid ABI uint256 return word")
    return int(data, 16)

def block_selector(anchor):
    return {"blockHash": block_hash(anchor), "requireCanonical": True}

def token_balance_request(contract, owner, anchor):
    # eth_call only; no signing, state override, fee, or transaction broadcast.
    return {"jsonrpc":"2.0", "id":1, "method":"eth_call",
            "params":[{"to":address(contract), "data":balance_of_calldata(owner)},
                      block_selector(anchor)]}

def contract_code_request(contract, anchor):
    return {"jsonrpc":"2.0", "id":2, "method":"eth_getCode",
            "params":[address(contract), block_selector(anchor)]}

def rpc_uint256_response(reply, expected_id=1):
    if (not isinstance(reply, dict) or reply.get("jsonrpc") != "2.0"
            or type(reply.get("id")) is not int or reply["id"] != expected_id
            or "error" in reply or "result" not in reply):
        raise ExplorerError(503, "RPC unavailable or error response")
    return decode_uint256_word(reply["result"])

def erc1271_valid_return(result):
    """Only ABI return decoding; not a signature verifier."""
    if not isinstance(result, str) or not re.fullmatch(r"0x[0-9a-f]{64}", result):
        raise ExplorerError(503, "invalid ERC-1271 ABI return")
    return result == "0x1626ba7e" + "0"*56

def shared_evidence(chain_id,genesis,network="unknown"):
    """Normalize actual RPC hex into shared SDK evidence; a verified registry names it."""
    from blood_crypto_sdk.core import Evidence,valid_evidence
    e=Evidence(block_hash(genesis)[2:],network,"evm-rpc",chain_id=quantity(chain_id))
    if not valid_evidence(e):
        raise ExplorerError(400,"invalid EVM identity")
    return e

def native_balance_request(owner,anchor):
    return {"jsonrpc":"2.0","id":3,"method":"eth_getBalance",
            "params":[address(owner),block_selector(anchor)]}
