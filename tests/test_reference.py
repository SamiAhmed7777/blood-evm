import unittest
from blood_crypto_sdk.core import ExplorerError
from blood_evm.reference import (ChainEvidence, Profile, discover, quantity, address,
    balance_of_calldata, decode_uint256_word, token_balance_request, contract_code_request,
    rpc_uint256_response, erc1271_valid_return, MAX_UINT256)

A="0x"+"a"*40
C="0x"+"c"*40
H="0x"+"f"*64
G="0x"+"b"*64

class EVMTests(unittest.TestCase):
    def test_quantity(self):
        self.assertEqual(quantity("0x1"),1)
        self.assertEqual(quantity("0x0"),0)
        self.assertEqual(quantity("0x"+"f"*64),MAX_UINT256)
    def test_reject_invalid_quantities(self):
        for x in ["0x00","0x","0x01","1","0x-1","0x"+"f"*65,True]:
            with self.assertRaises(ExplorerError): quantity(x)
    def test_address_bounds(self):
        for x in ["0x"+"a"*39, "0x"+"a"*41, "0x"+"A"*40,"not-address"]:
            with self.assertRaises(ExplorerError): address(x)
    def test_discover_no_manual_network_selection(self):
        profiles=[Profile("Fixture Ethereum", ChainEvidence(1,G))]
        self.assertEqual(discover("0x1",G,profiles)[0], "Fixture Ethereum")
    def test_chainid_alone_insufficient(self):
        self.assertEqual(discover("0x1",H,[Profile("Fixture Ethereum", ChainEvidence(1,G))])[0],"Unknown EVM chain")
    def test_genesis_alone_insufficient(self):
        self.assertEqual(discover("0x2",G,[Profile("Fixture Ethereum", ChainEvidence(1,G))])[0],"Unknown EVM chain")
    def test_ambiguous_profile(self):
        evidence=ChainEvidence(1,G)
        self.assertEqual(discover("0x1",G,[Profile("A",evidence),Profile("B",evidence)])[0],"Unknown EVM chain")
    def test_erc20_calldata(self):
        self.assertEqual(balance_of_calldata(A), "0x70a08231"+"0"*24+"a"*40)
    def test_anchored_call(self):
        req=token_balance_request(C,A,H)
        self.assertEqual(req["method"],"eth_call")
        self.assertEqual(req["params"][0]["to"],C)
        self.assertEqual(req["params"][1],{"blockHash":H,"requireCanonical":True})
    def test_code_query_read_only(self):
        self.assertEqual(contract_code_request(C,H)["method"],"eth_getCode")
    def test_malformed_anchor(self):
        with self.assertRaises(ExplorerError): token_balance_request(C,A,"latest")
    def test_abi_uint256(self):
        self.assertEqual(decode_uint256_word("0x"+"0"*63+"1"),1)
        self.assertEqual(decode_uint256_word("0x"+"f"*64),MAX_UINT256)
    def test_malformed_abi(self):
        for x in ["0x","0x0","0x"+"0"*63,"0x"+"0"*65]:
            with self.assertRaises(ExplorerError): decode_uint256_word(x)
    def test_rpc_error_not_zero(self):
        for reply in [{"jsonrpc":"2.0","id":1,"error":{"code":-32000}},
                      {"jsonrpc":"2.0","id":2,"result":"0x"+"0"*64},
                      {"jsonrpc":"2.0","id":True,"result":"0x"+"0"*64}]:
            with self.assertRaises(ExplorerError): rpc_uint256_response(reply)
    def test_zero_is_valid_response(self):
        self.assertEqual(rpc_uint256_response({"jsonrpc":"2.0","id":1,"result":"0x"+"0"*64}),0)
    def test_erc1271_return_decode(self):
        self.assertTrue(erc1271_valid_return("0x1626ba7e"+"0"*56))
        self.assertFalse(erc1271_valid_return("0x"+"f"*64))
        with self.assertRaises(ExplorerError): erc1271_valid_return("0x1626ba7e")

class SharedTests(unittest.TestCase):
    def test_shared_identity(self):
        from blood_evm.reference import shared_evidence
        from blood_crypto_sdk.core import classify,RegistryEntry
        e=shared_evidence("0x1",G,"main")
        self.assertEqual(classify(e,[RegistryEntry("ETH",e)]).label,"ETH")
    def test_native_balance_anchored(self):
        from blood_evm.reference import native_balance_request
        r=native_balance_request(A,H)
        self.assertEqual(r["method"],"eth_getBalance")
        self.assertEqual(r["params"][1],{"blockHash":H,"requireCanonical":True})
