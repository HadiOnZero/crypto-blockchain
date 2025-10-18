import argparse
import json
import time
from .blockchain import Blockchain
from .wallet import Wallet
from .transaction import Transaction

class CateCoinCLI:
    """
    Command Line Interface for CateCoin blockchain
    """
    
    def __init__(self):
        self.blockchain = None
        self.current_wallet = None
    
    def create_blockchain(self, difficulty: int = 4, mining_reward: float = 10.0):
        """Create a new blockchain"""
        self.blockchain = Blockchain(difficulty=difficulty, mining_reward=mining_reward)
        print(f"✅ Blockchain created with difficulty {difficulty} and mining reward {mining_reward} CateCoin")
    
    def create_wallet(self):
        """Create a new wallet"""
        wallet = Wallet()
        self.current_wallet = wallet
        print("✅ New wallet created!")
        print(f"📍 Address: {wallet.address}")
        print(f"🔑 Public Key: {wallet.public_key}")
        print(f"🔐 Private Key: {wallet.private_key}")
        print("⚠️  SAVE YOUR PRIVATE KEY SECURELY!")
    
    def import_wallet(self, private_key: str):
        """Import wallet from private key"""
        try:
            wallet = Wallet(private_key=private_key)
            self.current_wallet = wallet
            print("✅ Wallet imported successfully!")
            print(f"📍 Address: {wallet.address}")
            print(f"💰 Balance: {self.blockchain.get_balance(wallet.address)} CateCoin")
        except Exception as e:
            print(f"❌ Failed to import wallet: {e}")
    
    def check_balance(self, address: str = None):
        """Check balance"""
        if not address and self.current_wallet:
            address = self.current_wallet.address
        
        if not address:
            print("❌ No address provided and no current wallet")
            return
        
        try:
            balance = self.blockchain.get_balance(address)
            print(f"💰 Balance for {address}: {balance} CateCoin")
        except Exception as e:
            print(f"❌ Error checking balance: {e}")
    
    def send_transaction(self, recipient_address: str, amount: float):
        """Send CateCoin to another address"""
        if not self.current_wallet:
            print("❌ No wallet loaded. Create or import a wallet first.")
            return
        
        try:
            # Create transaction
            transaction = self.blockchain.create_transaction(
                sender_wallet=self.current_wallet,
                recipient_address=recipient_address,
                amount=amount
            )
            
            # Add to blockchain
            if self.blockchain.add_transaction(transaction):
                print("✅ Transaction created and added to pending transactions!")
                print(f"📤 From: {self.current_wallet.address}")
                print(f"📥 To: {recipient_address}")
                print(f"💰 Amount: {amount} CateCoin")
                print(f"🆔 Transaction ID: {transaction.transaction_id}")
            else:
                print("❌ Transaction validation failed")
                
        except ValueError as e:
            print(f"❌ Transaction failed: {e}")
        except Exception as e:
            print(f"❌ Error creating transaction: {e}")
    
    def mine_block(self):
        """Mine pending transactions"""
        if not self.current_wallet:
            print("❌ No wallet loaded. Create or import a wallet first.")
            return
        
        if not self.blockchain.pending_transactions:
            print("❌ No pending transactions to mine")
            return
        
        print("⛏️  Mining block...")
        start_time = time.time()
        
        try:
            new_block = self.blockchain.mine_pending_transactions(self.current_wallet.address)
            mining_time = time.time() - start_time
            
            print("✅ Block mined successfully!")
            print(f"🧱 Block Index: {new_block.index}")
            print(f"🔍 Block Hash: {new_block.hash}")
            print(f"⏱️  Mining Time: {mining_time:.2f} seconds")
            print(f"💰 Mining Reward: {self.blockchain.mining_reward} CateCoin")
            print(f"📊 New Balance: {self.blockchain.get_balance(self.current_wallet.address)} CateCoin")
            
        except Exception as e:
            print(f"❌ Mining failed: {e}")
    
    def show_chain(self):
        """Display blockchain information"""
        if not self.blockchain:
            print("❌ No blockchain created")
            return
        
        print(f"🧱 Blockchain Length: {len(self.blockchain.chain)}")
        print(f"⏳ Pending Transactions: {len(self.blockchain.pending_transactions)}")
        print(f"🔒 Chain Valid: {self.blockchain.is_chain_valid()}")
        print()
        
        # Show recent blocks
        print("📋 Recent Blocks:")
        for i, block in enumerate(self.blockchain.chain[-3:], start=max(0, len(self.blockchain.chain)-2)):
            print(f"  Block {i}: {block.hash[:16]}... ({len(block.transactions)} transactions)")
    
    def show_transactions(self, address: str = None):
        """Show transaction history"""
        if not address and self.current_wallet:
            address = self.current_wallet.address
        
        if not address:
            print("❌ No address provided and no current wallet")
            return
        
        try:
            transactions = self.blockchain.get_transaction_history(address)
            
            if not transactions:
                print(f"📭 No transactions found for {address}")
                return
            
            print(f"📋 Transaction History for {address}:")
            for tx in transactions[-10:]:  # Show last 10 transactions
                direction = "📤" if tx.sender_address == address else "📥"
                other_party = tx.recipient_address if tx.sender_address == address else tx.sender_address
                print(f"  {direction} {other_party[:10]}... - {tx.amount} CateCoin - {tx.transaction_id[:10]}...")
                
        except Exception as e:
            print(f"❌ Error getting transactions: {e}")
    
    def save_blockchain(self, filename: str):
        """Save blockchain to file"""
        try:
            self.blockchain.save_to_file(filename)
            print(f"✅ Blockchain saved to {filename}")
        except Exception as e:
            print(f"❌ Error saving blockchain: {e}")
    
    def load_blockchain(self, filename: str):
        """Load blockchain from file"""
        try:
            self.blockchain = Blockchain.load_from_file(filename)
            print(f"✅ Blockchain loaded from {filename}")
            print(f"🧱 Chain Length: {len(self.blockchain.chain)}")
            print(f"⏳ Pending Transactions: {len(self.blockchain.pending_transactions)}")
        except Exception as e:
            print(f"❌ Error loading blockchain: {e}")

def main():
    """Main CLI function"""
    cli = CateCoinCLI()
    
    parser = argparse.ArgumentParser(description='CateCoin Blockchain CLI')
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Create blockchain
    create_parser = subparsers.add_parser('create-blockchain', help='Create new blockchain')
    create_parser.add_argument('--difficulty', type=int, default=4, help='Mining difficulty (default: 4)')
    create_parser.add_argument('--reward', type=float, default=10.0, help='Mining reward (default: 10.0)')
    
    # Wallet commands
    wallet_parser = subparsers.add_parser('create-wallet', help='Create new wallet')
    import_parser = subparsers.add_parser('import-wallet', help='Import wallet from private key')
    import_parser.add_argument('private_key', help='Private key in hex format')
    
    # Transaction commands
    send_parser = subparsers.add_parser('send', help='Send CateCoin')
    send_parser.add_argument('recipient', help='Recipient address')
    send_parser.add_argument('amount', type=float, help='Amount to send')
    
    balance_parser = subparsers.add_parser('balance', help='Check balance')
    balance_parser.add_argument('--address', help='Address to check (default: current wallet)')
    
    # Mining
    mine_parser = subparsers.add_parser('mine', help='Mine pending transactions')
    
    # Information
    chain_parser = subparsers.add_parser('chain', help='Show blockchain info')
    tx_parser = subparsers.add_parser('transactions', help='Show transaction history')
    tx_parser.add_argument('--address', help='Address to check (default: current wallet)')
    
    # File operations
    save_parser = subparsers.add_parser('save', help='Save blockchain to file')
    save_parser.add_argument('filename', help='Filename to save to')
    
    load_parser = subparsers.add_parser('load', help='Load blockchain from file')
    load_parser.add_argument('filename', help='Filename to load from')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    # Execute commands
    try:
        if args.command == 'create-blockchain':
            cli.create_blockchain(args.difficulty, args.reward)
            
        elif args.command == 'create-wallet':
            if not cli.blockchain:
                print("❌ Create blockchain first")
                return
            cli.create_wallet()
            
        elif args.command == 'import-wallet':
            if not cli.blockchain:
                print("❌ Create blockchain first")
                return
            cli.import_wallet(args.private_key)
            
        elif args.command == 'send':
            if not cli.blockchain:
                print("❌ Create blockchain first")
                return
            cli.send_transaction(args.recipient, args.amount)
            
        elif args.command == 'balance':
            if not cli.blockchain:
                print("❌ Create blockchain first")
                return
            cli.check_balance(args.address)
            
        elif args.command == 'mine':
            if not cli.blockchain:
                print("❌ Create blockchain first")
                return
            cli.mine_block()
            
        elif args.command == 'chain':
            if not cli.blockchain:
                print("❌ Create blockchain first")
                return
            cli.show_chain()
            
        elif args.command == 'transactions':
            if not cli.blockchain:
                print("❌ Create blockchain first")
                return
            cli.show_transactions(args.address)
            
        elif args.command == 'save':
            if not cli.blockchain:
                print("❌ Create blockchain first")
                return
            cli.save_blockchain(args.filename)
            
        elif args.command == 'load':
            cli.load_blockchain(args.filename)
            
    except KeyboardInterrupt:
        print("\n👋 Goodbye!")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == '__main__':
    main()