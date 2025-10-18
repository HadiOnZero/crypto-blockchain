import json
import secrets
from typing import Dict, Any, Optional
from ecdsa import SigningKey, VerifyingKey, SECP256k1

class Wallet:
    """
    Class representing a CateCoin wallet
    """
    
    def __init__(self, private_key: Optional[str] = None):
        """
        Initialize a new wallet
        
        Args:
            private_key: Optional private key in hex format. If None, generates new key pair.
        """
        if private_key:
            # Use existing private key
            self.private_key = private_key
            self.private_key_obj = SigningKey.from_string(bytes.fromhex(private_key), curve=SECP256k1)
        else:
            # Generate new key pair
            self.private_key_obj = SigningKey.generate(curve=SECP256k1)
            self.private_key = self.private_key_obj.to_string().hex()
        
        # Derive public key from private key
        self.public_key_obj = self.private_key_obj.verifying_key
        self.public_key = self.public_key_obj.to_string().hex()
        
        # Generate wallet address (first 20 bytes of public key hash)
        self.address = self._generate_address()
        
        # Balance tracking
        self.balance = 0.0
    
    def _generate_address(self) -> str:
        """
        Generate wallet address from public key
        
        Returns:
            str: Wallet address
        """
        import hashlib
        
        # Hash the public key
        public_key_bytes = bytes.fromhex(self.public_key)
        sha256_hash = hashlib.sha256(public_key_bytes).digest()
        
        # Take first 20 bytes as address
        address = sha256_hash[:20].hex()
        
        return address
    
    def get_balance(self) -> float:
        """
        Get current wallet balance
        
        Returns:
            float: Wallet balance
        """
        return self.balance
    
    def update_balance(self, amount: float) -> None:
        """
        Update wallet balance
        
        Args:
            amount: Amount to add (can be negative)
        """
        self.balance += amount
    
    def sign_message(self, message: str) -> str:
        """
        Sign a message with private key
        
        Args:
            message: Message to sign
            
        Returns:
            str: Signature in hex format
        """
        signature = self.private_key_obj.sign(message.encode())
        return signature.hex()
    
    def verify_signature(self, message: str, signature: str, public_key: str) -> bool:
        """
        Verify a signature
        
        Args:
            message: Original message
            signature: Signature in hex format
            public_key: Public key in hex format
            
        Returns:
            bool: True if signature is valid
        """
        try:
            # Create verifying key from public key
            verifying_key = VerifyingKey.from_string(bytes.fromhex(public_key), curve=SECP256k1)
            
            # Verify signature
            signature_bytes = bytes.fromhex(signature)
            return verifying_key.verify(signature_bytes, message.encode())
            
        except Exception:
            return False
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Convert wallet to dictionary
        
        Returns:
            Dict: Wallet data as dictionary
        """
        return {
            "address": self.address,
            "public_key": self.public_key,
            "private_key": self.private_key,
            "balance": self.balance
        }
    
    def save_to_file(self, filename: str, password: Optional[str] = None) -> None:
        """
        Save wallet to file
        
        Args:
            filename: File to save wallet to
            password: Optional password for encryption
        """
        wallet_data = self.to_dict()
        
        if password:
            # Simple encryption (in production, use proper encryption)
            import base64
            data_str = json.dumps(wallet_data)
            # This is a simple example - in production use proper encryption
            encrypted_data = base64.b64encode(data_str.encode()).decode()
            wallet_data = {"encrypted": True, "data": encrypted_data}
        
        with open(filename, 'w') as f:
            json.dump(wallet_data, f, indent=2)
    
    @classmethod
    def load_from_file(cls, filename: str, password: Optional[str] = None) -> 'Wallet':
        """
        Load wallet from file
        
        Args:
            filename: File to load wallet from
            password: Optional password for decryption
            
        Returns:
            Wallet: Loaded wallet instance
        """
        with open(filename, 'r') as f:
            wallet_data = json.load(f)
        
        if wallet_data.get("encrypted"):
            if not password:
                raise ValueError("Password required for encrypted wallet")
            
            # Simple decryption (in production, use proper decryption)
            import base64
            encrypted_data = wallet_data["data"]
            data_str = base64.b64decode(encrypted_data.encode()).decode()
            wallet_data = json.loads(data_str)
        
        # Create wallet from private key
        wallet = cls(private_key=wallet_data["private_key"])
        wallet.balance = wallet_data.get("balance", 0.0)
        
        return wallet
    
    @classmethod
    def generate_mnemonic_phrase(cls, words: int = 12) -> str:
        """
        Generate a mnemonic phrase for wallet backup
        
        Args:
            words: Number of words in mnemonic (12, 15, 18, 21, or 24)
            
        Returns:
            str: Mnemonic phrase
        """
        # Simple word list (in production, use BIP39 word list)
        word_list = [
            "cat", "dog", "fish", "bird", "mouse", "rabbit", "hamster", "turtle",
            "snake", "lizard", "frog", "toad", "bat", "bear", "wolf", "fox",
            "lion", "tiger", "elephant", "giraffe", "zebra", "horse", "cow", "pig"
        ]
        
        # Generate random words
        mnemonic_words = [secrets.choice(word_list) for _ in range(words)]
        
        return " ".join(mnemonic_words)
    
    def __repr__(self) -> str:
        return f"Wallet(address={self.address}, balance={self.balance})"