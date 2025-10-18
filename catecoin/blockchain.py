import json
import time
import hashlib
from typing import List, Dict, Any, Optional
from .block import Block
from .transaction import Transaction
from .wallet import Wallet

class Blockchain:
    """
    Class representing the CateCoin blockchain
    """
    
    def __init__(self, difficulty: int = 4, mining_reward: float = 10.0):
        """
        Initialize a new blockchain
        
        Args:
            difficulty: Difficulty level for proof of work
            mining_reward: Reward for mining a block
        """
        self.difficulty = difficulty
        self.mining_reward = mining_reward
        self.chain: List[Block] = []
        self.pending_transactions: List[Transaction] = []
        self.wallets: Dict[str, Wallet] = {}
        
        # Create genesis block
        self.create_genesis_block()
    
    def create_genesis_block(self) -> None:
        """
        Create the first block in the blockchain (genesis block)
        """
        genesis_transaction = Transaction(
            sender_address="0",
            recipient_address="genesis",
            amount=0,
            timestamp=time.time()
        )
        
        genesis_block = Block(
            index=0,
            transactions=[genesis_transaction.to_dict()],
            timestamp=time.time(),
            previous_hash="0"
        )
        
        # Mine the genesis block
        genesis_block.mine_block(self.difficulty)
        
        self.chain.append(genesis_block)
    
    def get_latest_block(self) -> Block:
        """
        Get the latest block in the chain
        
        Returns:
            Block: Latest block
        """
        return self.chain[-1]
    
    def get_balance(self, address: str) -> float:
        """
        Get balance for a specific address
        
        Args:
            address: Wallet address
            
        Returns:
            float: Balance
        """
        balance = 0.0
        
        # Iterate through all blocks and transactions
        for block in self.chain:
            for transaction_data in block.transactions:
                transaction = Transaction.from_dict(transaction_data)
                
                # Add to balance if received
                if transaction.recipient_address == address:
                    balance += transaction.amount
                
                # Subtract from balance if sent
                if transaction.sender_address == address:
                    balance -= transaction.amount
        
        return balance
    
    def create_transaction(self, sender_wallet: Wallet, recipient_address: str, amount: float) -> Transaction:
        """
        Create a new transaction
        
        Args:
            sender_wallet: Sender's wallet
            recipient_address: Recipient's address
            amount: Amount to send
            
        Returns:
            Transaction: New transaction
            
        Raises:
            ValueError: If insufficient balance
        """
        # Check balance
        sender_balance = self.get_balance(sender_wallet.address)
        if sender_balance < amount:
            raise ValueError(f"Insufficient balance. Available: {sender_balance}, Required: {amount}")
        
        # Create transaction
        transaction = Transaction(
            sender_address=sender_wallet.address,
            recipient_address=recipient_address,
            amount=amount,
            timestamp=time.time()
        )
        
        # Sign transaction
        transaction.sign_transaction(sender_wallet.private_key)
        
        return transaction
    
    def add_transaction(self, transaction: Transaction) -> bool:
        """
        Add transaction to pending transactions
        
        Args:
            transaction: Transaction to add
            
        Returns:
            bool: True if transaction was added successfully
        """
        if not transaction.is_valid():
            return False
        
        # Check sender balance for regular transactions
        if transaction.sender_address != "0":
            sender_balance = self.get_balance(transaction.sender_address)
            if sender_balance < transaction.amount:
                return False
        
        self.pending_transactions.append(transaction)
        return True
    
    def mine_pending_transactions(self, mining_reward_address: str) -> Block:
        """
        Mine pending transactions and create new block
        
        Args:
            mining_reward_address: Address to receive mining reward
            
        Returns:
            Block: Newly mined block
        """
        # Create mining reward transaction
        reward_transaction = Transaction(
            sender_address="0",
            recipient_address=mining_reward_address,
            amount=self.mining_reward,
            timestamp=time.time()
        )
        
        # Add reward transaction to pending transactions
        self.pending_transactions.append(reward_transaction)
        
        # Create new block
        new_block = Block(
            index=len(self.chain),
            transactions=[tx.to_dict() for tx in self.pending_transactions],
            timestamp=time.time(),
            previous_hash=self.get_latest_block().hash
        )
        
        # Mine the block
        new_block.mine_block(self.difficulty)
        
        # Add block to chain
        self.chain.append(new_block)
        
        # Clear pending transactions
        self.pending_transactions = []
        
        return new_block
    
    def get_chain_length(self) -> int:
        """
        Get the length of the blockchain
        
        Returns:
            int: Number of blocks in chain
        """
        return len(self.chain)
    
    def is_chain_valid(self) -> bool:
        """
        Validate the entire blockchain
        
        Returns:
            bool: True if chain is valid
        """
        for i in range(1, len(self.chain)):
            current_block = self.chain[i]
            previous_block = self.chain[i - 1]
            
            # Check if current block's hash is correct
            if current_block.hash != current_block.calculate_hash():
                return False
            
            # Check if previous hash matches
            if current_block.previous_hash != previous_block.hash:
                return False
            
            # Check if block is properly mined
            target = "0" * self.difficulty
            if current_block.hash[:self.difficulty] != target:
                return False
            
            # Validate all transactions in the block
            for transaction_data in current_block.transactions:
                transaction = Transaction.from_dict(transaction_data)
                if not transaction.is_valid():
                    return False
        
        return True
    
    def get_transaction_history(self, address: str) -> List[Transaction]:
        """
        Get transaction history for an address
        
        Args:
            address: Wallet address
            
        Returns:
            List[Transaction]: List of transactions
        """
        transactions = []
        
        for block in self.chain:
            for transaction_data in block.transactions:
                transaction = Transaction.from_dict(transaction_data)
                if (transaction.sender_address == address or 
                    transaction.recipient_address == address):
                    transactions.append(transaction)
        
        return transactions
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Convert blockchain to dictionary
        
        Returns:
            Dict: Blockchain data as dictionary
        """
        return {
            "difficulty": self.difficulty,
            "mining_reward": self.mining_reward,
            "chain": [block.to_dict() for block in self.chain],
            "pending_transactions": [tx.to_dict() for tx in self.pending_transactions]
        }
    
    @classmethod
    def from_dict(cls, blockchain_dict: Dict[str, Any]) -> 'Blockchain':
        """
        Create blockchain from dictionary
        
        Args:
            blockchain_dict: Dictionary containing blockchain data
            
        Returns:
            Blockchain: New Blockchain instance
        """
        blockchain = cls(
            difficulty=blockchain_dict["difficulty"],
            mining_reward=blockchain_dict["mining_reward"]
        )
        
        # Reconstruct chain
        blockchain.chain = [Block.from_dict(block_dict) for block_dict in blockchain_dict["chain"]]
        
        # Reconstruct pending transactions
        blockchain.pending_transactions = [
            Transaction.from_dict(tx_dict) for tx_dict in blockchain_dict["pending_transactions"]
        ]
        
        return blockchain
    
    def save_to_file(self, filename: str) -> None:
        """
        Save blockchain to file
        
        Args:
            filename: File to save blockchain to
        """
        with open(filename, 'w') as f:
            json.dump(self.to_dict(), f, indent=2)
    
    @classmethod
    def load_from_file(cls, filename: str) -> 'Blockchain':
        """
        Load blockchain from file
        
        Args:
            filename: File to load blockchain from
            
        Returns:
            Blockchain: Loaded blockchain instance
        """
        with open(filename, 'r') as f:
            blockchain_dict = json.load(f)
        
        return cls.from_dict(blockchain_dict)
    
    def __repr__(self) -> str:
        return f"Blockchain(length={len(self.chain)}, difficulty={self.difficulty}, pending_tx={len(self.pending_transactions)})"