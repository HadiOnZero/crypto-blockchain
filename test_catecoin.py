#!/usr/bin/env python3
"""
CateCoin Testing Script
Test all functionality of the CateCoin blockchain
"""

import unittest
import json
import time
import os
from catecoin.blockchain import Blockchain
from catecoin.wallet import Wallet
from catecoin.transaction import Transaction
from catecoin.block import Block

class TestCateCoin(unittest.TestCase):
    """Test cases for CateCoin blockchain"""
    
    def setUp(self):
        """Set up test environment"""
        self.blockchain = Blockchain(difficulty=2, mining_reward=10.0)
        self.wallet1 = Wallet()
        self.wallet2 = Wallet()
    
    def test_wallet_creation(self):
        """Test wallet creation"""
        wallet = Wallet()
        
        # Test that wallet has address, public key, and private key
        self.assertIsNotNone(wallet.address)
        self.assertIsNotNone(wallet.public_key)
        self.assertIsNotNone(wallet.private_key)
        
        # Test that address is 40 characters (20 bytes hex)
        self.assertEqual(len(wallet.address), 40)
        
        # Test that public key is longer than address
        self.assertGreater(len(wallet.public_key), len(wallet.address))
    
    def test_wallet_from_private_key(self):
        """Test wallet creation from existing private key"""
        original_wallet = Wallet()
        private_key = original_wallet.private_key
        
        # Create new wallet from private key
        imported_wallet = Wallet(private_key=private_key)
        
        # Test that wallets have same address and public key
        self.assertEqual(original_wallet.address, imported_wallet.address)
        self.assertEqual(original_wallet.public_key, imported_wallet.public_key)
    
    def test_transaction_creation(self):
        """Test transaction creation"""
        transaction = Transaction(
            sender_address=self.wallet1.address,
            recipient_address=self.wallet2.address,
            amount=5.0
        )
        
        # Test transaction properties
        self.assertEqual(transaction.sender_address, self.wallet1.address)
        self.assertEqual(transaction.recipient_address, self.wallet2.address)
        self.assertEqual(transaction.amount, 5.0)
        self.assertIsNotNone(transaction.transaction_id)
    
    def test_transaction_signing(self):
        """Test transaction signing and verification"""
        transaction = Transaction(
            sender_address=self.wallet1.address,
            recipient_address=self.wallet2.address,
            amount=5.0
        )
        
        # Sign transaction
        transaction.sign_transaction(self.wallet1.private_key)
        
        # Test that signature was created
        self.assertIsNotNone(transaction.signature)
        
        # Test signature verification
        self.assertTrue(transaction.verify_signature())
    
    def test_invalid_transaction_signature(self):
        """Test invalid transaction signature"""
        transaction = Transaction(
            sender_address=self.wallet1.address,
            recipient_address=self.wallet2.address,
            amount=5.0
        )
        
        # Sign with wrong private key
        wrong_wallet = Wallet()
        transaction.sign_transaction(wrong_wallet.private_key)
        
        # Test that signature verification fails
        self.assertFalse(transaction.verify_signature())
    
    def test_block_creation(self):
        """Test block creation"""
        transactions = [
            Transaction(
                sender_address=self.wallet1.address,
                recipient_address=self.wallet2.address,
                amount=5.0
            ).to_dict()
        ]
        
        block = Block(
            index=1,
            transactions=transactions,
            timestamp=time.time(),
            previous_hash="previous_hash"
        )
        
        # Test block properties
        self.assertEqual(block.index, 1)
        self.assertEqual(len(block.transactions), 1)
        self.assertIsNotNone(block.hash)
        self.assertEqual(block.previous_hash, "previous_hash")
    
    def test_block_mining(self):
        """Test block mining"""
        transactions = [
            Transaction(
                sender_address=self.wallet1.address,
                recipient_address=self.wallet2.address,
                amount=5.0
            ).to_dict()
        ]
        
        block = Block(
            index=1,
            transactions=transactions,
            timestamp=time.time(),
            previous_hash="previous_hash"
        )
        
        # Mine block with difficulty 2
        block.mine_block(2)
        
        # Test that block hash starts with required zeros
        self.assertTrue(block.hash.startswith("00"))
    
    def test_blockchain_creation(self):
        """Test blockchain creation"""
        # Test that blockchain has genesis block
        self.assertEqual(len(self.blockchain.chain), 1)
        
        # Test genesis block properties
        genesis_block = self.blockchain.chain[0]
        self.assertEqual(genesis_block.index, 0)
        self.assertEqual(genesis_block.previous_hash, "0")
    
    def test_blockchain_balance(self):
        """Test balance calculation"""
        # Mine some blocks to get rewards
        self.blockchain.mine_pending_transactions(self.wallet1.address)
        self.blockchain.mine_pending_transactions(self.wallet1.address)
        
        # Test balance
        balance = self.blockchain.get_balance(self.wallet1.address)
        self.assertEqual(balance, 20.0)  # 2 blocks * 10 reward
        
    def test_transaction_addition(self):
        """Test adding transactions to blockchain"""
        # Mine initial block to get funds
        self.blockchain.mine_pending_transactions(self.wallet1.address)
        
        # Create and add transaction
        transaction = self.blockchain.create_transaction(
            sender_wallet=self.wallet1,
            recipient_address=self.wallet2.address,
            amount=5.0
        )
        
        # Add transaction to pending
        result = self.blockchain.add_transaction(transaction)
        self.assertTrue(result)
        
        # Test that transaction is in pending
        self.assertEqual(len(self.blockchain.pending_transactions), 1)
    
    def test_insufficient_balance(self):
        """Test transaction with insufficient balance"""
        # Try to create transaction without mining (no balance)
        with self.assertRaises(ValueError):
            self.blockchain.create_transaction(
                sender_wallet=self.wallet1,
                recipient_address=self.wallet2.address,
                amount=5.0
            )
    
    def test_blockchain_validation(self):
        """Test blockchain validation"""
        # Test initial blockchain is valid
        self.assertTrue(self.blockchain.is_chain_valid())
        
        # Mine a block
        self.blockchain.mine_pending_transactions(self.wallet1.address)
        
        # Test blockchain is still valid
        self.assertTrue(self.blockchain.is_chain_valid())
    
    def test_transaction_history(self):
        """Test transaction history"""
        # Mine initial block
        self.blockchain.mine_pending_transactions(self.wallet1.address)
        
        # Create transactions
        tx1 = self.blockchain.create_transaction(
            sender_wallet=self.wallet1,
            recipient_address=self.wallet2.address,
            amount=5.0
        )
        self.blockchain.add_transaction(tx1)
        
        # Mine block
        self.blockchain.mine_pending_transactions(self.wallet1.address)
        
        # Get transaction history
        history = self.blockchain.get_transaction_history(self.wallet1.address)
        
        # Test that we have transactions
        self.assertGreater(len(history), 0)
    
    def test_blockchain_serialization(self):
        """Test blockchain serialization and deserialization"""
        # Mine some blocks
        self.blockchain.mine_pending_transactions(self.wallet1.address)
        
        # Convert to dict
        blockchain_dict = self.blockchain.to_dict()
        
        # Test serialization
        self.assertIsInstance(blockchain_dict, dict)
        self.assertIn('chain', blockchain_dict)
        self.assertIn('difficulty', blockchain_dict)
        
        # Convert back to blockchain
        new_blockchain = Blockchain.from_dict(blockchain_dict)
        
        # Test that blockchains are equivalent
        self.assertEqual(len(new_blockchain.chain), len(self.blockchain.chain))
        self.assertEqual(new_blockchain.difficulty, self.blockchain.difficulty)
    
    def test_wallet_serialization(self):
        """Test wallet serialization"""
        wallet_dict = self.wallet1.to_dict()
        
        # Test that wallet data is correct
        self.assertEqual(wallet_dict['address'], self.wallet1.address)
        self.assertEqual(wallet_dict['public_key'], self.wallet1.public_key)
        self.assertEqual(wallet_dict['private_key'], self.wallet1.private_key)
    
    def test_transaction_serialization(self):
        """Test transaction serialization"""
        transaction = Transaction(
            sender_address=self.wallet1.address,
            recipient_address=self.wallet2.address,
            amount=5.0
        )
        transaction.sign_transaction(self.wallet1.private_key)
        
        # Convert to dict
        tx_dict = transaction.to_dict()
        
        # Test serialization
        self.assertEqual(tx_dict['sender_address'], self.wallet1.address)
        self.assertEqual(tx_dict['recipient_address'], self.wallet2.address)
        self.assertEqual(tx_dict['amount'], 5.0)
        self.assertIsNotNone(tx_dict['signature'])
        
        # Convert back to transaction
        new_transaction = Transaction.from_dict(tx_dict)
        
        # Test that transactions are equivalent
        self.assertEqual(new_transaction.transaction_id, transaction.transaction_id)
        self.assertTrue(new_transaction.verify_signature())

class TestIntegration(unittest.TestCase):
    """Integration tests for complete workflow"""
    
    def test_complete_workflow(self):
        """Test complete workflow: create wallets, mine, send transactions"""
        blockchain = Blockchain(difficulty=2, mining_reward=10.0)
        wallet1 = Wallet()
        wallet2 = Wallet()
        
        # Mine initial block to get funds
        blockchain.mine_pending_transactions(wallet1.address)
        
        # Check balance
        balance1 = blockchain.get_balance(wallet1.address)
        self.assertEqual(balance1, 10.0)
        
        # Create and send transaction
        transaction = blockchain.create_transaction(
            sender_wallet=wallet1,
            recipient_address=wallet2.address,
            amount=3.0
        )
        
        # Add transaction to blockchain
        result = blockchain.add_transaction(transaction)
        self.assertTrue(result)
        
        # Mine block with transaction
        blockchain.mine_pending_transactions(wallet1.address)
        
        # Check final balances
        final_balance1 = blockchain.get_balance(wallet1.address)
        final_balance2 = blockchain.get_balance(wallet2.address)
        
        # wallet1: 10 (initial) - 3 (sent) + 10 (mining reward) = 17
        # wallet2: 0 (initial) + 3 (received) = 3
        self.assertEqual(final_balance1, 17.0)
        self.assertEqual(final_balance2, 3.0)
        
        # Test blockchain is valid
        self.assertTrue(blockchain.is_chain_valid())

def run_tests():
    """Run all tests"""
    print("🧪 Running CateCoin Tests...")
    print("=" * 50)
    
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add test cases
    suite.addTests(loader.loadTestsFromTestCase(TestCateCoin))
    suite.addTests(loader.loadTestsFromTestCase(TestIntegration))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Print summary
    print("\n" + "=" * 50)
    if result.wasSuccessful():
        print("✅ All tests passed!")
    else:
        print(f"❌ {len(result.failures)} test(s) failed")
        print(f"❌ {len(result.errors)} error(s)")
    
    return result.wasSuccessful()

if __name__ == '__main__':
    success = run_tests()
    exit(0 if success else 1)