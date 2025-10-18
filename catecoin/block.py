import hashlib
import json
import time
from typing import List, Dict, Any

class Block:
    """
    Class representing a block in the blockchain
    """
    
    def __init__(self, index: int, transactions: List[Dict], timestamp: float, previous_hash: str, nonce: int = 0):
        """
        Initialize a new block
        
        Args:
            index: Block index in the chain
            transactions: List of transactions in the block
            timestamp: Time when block was created
            previous_hash: Hash of the previous block
            nonce: Number used for proof of work
        """
        self.index = index
        self.transactions = transactions
        self.timestamp = timestamp
        self.previous_hash = previous_hash
        self.nonce = nonce
        self.hash = self.calculate_hash()
    
    def calculate_hash(self) -> str:
        """
        Calculate the hash of the block using SHA-256
        
        Returns:
            str: Hash of the block
        """
        block_string = json.dumps({
            "index": self.index,
            "transactions": self.transactions,
            "timestamp": self.timestamp,
            "previous_hash": self.previous_hash,
            "nonce": self.nonce
        }, sort_keys=True)
        
        return hashlib.sha256(block_string.encode()).hexdigest()
    
    def mine_block(self, difficulty: int) -> None:
        """
        Mine the block with proof of work
        
        Args:
            difficulty: Number of leading zeros required in hash
        """
        target = "0" * difficulty
        
        while self.hash[:difficulty] != target:
            self.nonce += 1
            self.hash = self.calculate_hash()
        
        print(f"Block mined: {self.hash}")
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Convert block to dictionary
        
        Returns:
            Dict: Block data as dictionary
        """
        return {
            "index": self.index,
            "transactions": self.transactions,
            "timestamp": self.timestamp,
            "previous_hash": self.previous_hash,
            "nonce": self.nonce,
            "hash": self.hash
        }
    
    @classmethod
    def from_dict(cls, block_dict: Dict[str, Any]) -> 'Block':
        """
        Create block from dictionary
        
        Args:
            block_dict: Dictionary containing block data
            
        Returns:
            Block: New Block instance
        """
        block = cls(
            index=block_dict["index"],
            transactions=block_dict["transactions"],
            timestamp=block_dict["timestamp"],
            previous_hash=block_dict["previous_hash"],
            nonce=block_dict["nonce"]
        )
        block.hash = block_dict["hash"]
        return block
    
    def __repr__(self) -> str:
        return f"Block(index={self.index}, hash={self.hash[:10]}..., transactions={len(self.transactions)})"