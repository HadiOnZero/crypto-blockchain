import json
import hashlib
import secrets
from typing import Dict, Any, Optional
from ecdsa import SigningKey, VerifyingKey, SECP256k1
from ecdsa.keys import BadSignatureError

class Transaction:
    """
    Class representing a transaction in the CateCoin blockchain
    """
    
    def __init__(self, sender_address: str, recipient_address: str, amount: float, 
                 timestamp: Optional[float] = None, signature: Optional[str] = None):
        """
        Initialize a new transaction
        
        Args:
            sender_address: Public key of sender (hex string)
            recipient_address: Public key of recipient (hex string)
            amount: Amount of CateCoin to transfer
            timestamp: Time of transaction
            signature: Digital signature of transaction
        """
        self.sender_address = sender_address
        self.recipient_address = recipient_address
        self.amount = amount
        self.timestamp = timestamp or time.time()
        self.signature = signature
        self.transaction_id = self.calculate_transaction_id()
    
    def calculate_transaction_id(self) -> str:
        """
        Calculate unique transaction ID using hash
        
        Returns:
            str: Transaction ID (hash)
        """
        transaction_data = json.dumps({
            "sender": self.sender_address,
            "recipient": self.recipient_address,
            "amount": self.amount,
            "timestamp": self.timestamp
        }, sort_keys=True)
        
        return hashlib.sha256(transaction_data.encode()).hexdigest()
    
    def sign_transaction(self, private_key: str) -> None:
        """
        Sign the transaction with private key
        
        Args:
            private_key: Private key in hex format
        """
        # Convert hex private key to bytes
        private_key_bytes = bytes.fromhex(private_key)
        
        # Create signing key from private key
        signing_key = SigningKey.from_string(private_key_bytes, curve=SECP256k1)
        
        # Create message to sign (transaction data without signature)
        message = self.get_message_to_sign()
        
        # Sign the message
        signature = signing_key.sign(message.encode())
        
        # Convert signature to hex
        self.signature = signature.hex()
    
    def get_message_to_sign(self) -> str:
        """
        Get the message that should be signed
        
        Returns:
            str: Message to sign
        """
        return json.dumps({
            "sender": self.sender_address,
            "recipient": self.recipient_address,
            "amount": self.amount,
            "timestamp": self.timestamp,
            "transaction_id": self.transaction_id
        }, sort_keys=True)
    
    def verify_signature(self) -> bool:
        """
        Verify the transaction signature
        
        Returns:
            bool: True if signature is valid, False otherwise
        """
        if not self.signature:
            return False
        
        try:
            # Convert sender public key from hex to bytes
            public_key_bytes = bytes.fromhex(self.sender_address)
            
            # Create verifying key from public key
            verifying_key = VerifyingKey.from_string(public_key_bytes, curve=SECP256k1)
            
            # Convert signature from hex to bytes
            signature_bytes = bytes.fromhex(self.signature)
            
            # Get message that was signed
            message = self.get_message_to_sign()
            
            # Verify signature
            return verifying_key.verify(signature_bytes, message.encode())
            
        except (BadSignatureError, ValueError, Exception):
            return False
    
    def is_valid(self) -> bool:
        """
        Check if transaction is valid
        
        Returns:
            bool: True if transaction is valid
        """
        # Basic validation
        if not self.sender_address or not self.recipient_address:
            return False
        
        if self.amount <= 0:
            return False
        
        # For mining rewards, no signature needed
        if self.sender_address == "0":
            return True
        
        # For regular transactions, signature must be valid
        return self.verify_signature()
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Convert transaction to dictionary
        
        Returns:
            Dict: Transaction data as dictionary
        """
        return {
            "transaction_id": self.transaction_id,
            "sender_address": self.sender_address,
            "recipient_address": self.recipient_address,
            "amount": self.amount,
            "timestamp": self.timestamp,
            "signature": self.signature
        }
    
    @classmethod
    def from_dict(cls, transaction_dict: Dict[str, Any]) -> 'Transaction':
        """
        Create transaction from dictionary
        
        Args:
            transaction_dict: Dictionary containing transaction data
            
        Returns:
            Transaction: New Transaction instance
        """
        return cls(
            sender_address=transaction_dict["sender_address"],
            recipient_address=transaction_dict["recipient_address"],
            amount=transaction_dict["amount"],
            timestamp=transaction_dict["timestamp"],
            signature=transaction_dict.get("signature")
        )
    
    def __repr__(self) -> str:
        return f"Transaction(id={self.transaction_id[:10]}..., {self.sender_address[:10]}... -> {self.recipient_address[:10]}..., amount={self.amount})"

# Import time module
import time