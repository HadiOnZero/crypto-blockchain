# 🐱 CateCoin - Blockchain Cryptocurrency

A simple blockchain cryptocurrency implementation in Python3. CateCoin is a decentralized digital currency that uses proof-of-work consensus and digital signatures for secure transactions.

## 🚀 Features

- **🔐 Secure Transactions**: Digital signatures using ECDSA cryptography
- **⛏️ Proof-of-Work Mining**: Mine blocks and earn CateCoin rewards
- **💼 Wallet System**: Create and manage wallets with public/private key pairs
- **🌐 REST API**: HTTP API for blockchain interaction
- **🖥️ CLI Interface**: Command-line interface for testing and development
- **📊 Balance Tracking**: Real-time balance calculation
- **🔗 Chain Validation**: Verify blockchain integrity
- **💾 Persistence**: Save and load blockchain data

## 📦 Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd catecoin
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## 🚀 Quick Start

### CLI Mode
Run the interactive CLI:
```bash
python main.py --cli
```

Example CLI usage:
```bash
# Create blockchain
python main.py --cli create-blockchain

# Create wallet
python main.py --cli create-wallet

# Check balance
python main.py --cli balance

# Send CateCoin
python main.py --cli send <recipient-address> <amount>

# Mine pending transactions
python main.py --cli mine

# Show blockchain info
python main.py --cli chain
```

### API Mode
Start the API server:
```bash
python main.py --api --port 5000
```

API endpoints:
- `GET /` - API information
- `GET /chain` - Get blockchain data
- `GET /balance/<address>` - Get balance for address
- `POST /transaction` - Create new transaction
- `GET /mine/<address>` - Mine pending transactions
- `POST /wallet/create` - Create new wallet
- `GET /wallet/<address>` - Get wallet info
- `GET /transactions/<address>` - Get transaction history

## 🧪 Testing

Run the comprehensive test suite:
```bash
python test_catecoin.py
```

## 📖 Usage Examples

### Creating a Wallet
```python
from catecoin.wallet import Wallet

# Create new wallet
wallet = Wallet()
print(f"Address: {wallet.address}")
print(f"Private Key: {wallet.private_key}")
print(f"Public Key: {wallet.public_key}")
```

### Creating a Blockchain
```python
from catecoin.blockchain import Blockchain

# Create blockchain with difficulty 4 and 10 CateCoin mining reward
blockchain = Blockchain(difficulty=4, mining_reward=10.0)
```

### Creating Transactions
```python
# Create transaction
transaction = blockchain.create_transaction(
    sender_wallet=wallet1,
    recipient_address=wallet2.address,
    amount=5.0
)

# Add to blockchain
blockchain.add_transaction(transaction)
```

### Mining Blocks
```python
# Mine pending transactions
new_block = blockchain.mine_pending_transactions(miner_address)
```

## 🔧 Architecture

### Core Components

1. **Block** (`catecoin/block.py`)
   - Stores transaction data
   - Contains proof-of-work nonce
   - Links to previous block via hash

2. **Transaction** (`catecoin/transaction.py`)
   - Digital signatures for security
   - Sender/recipient addresses
   - Amount and timestamp

3. **Wallet** (`catecoin/wallet.py`)
   - Public/private key pairs
   - Address generation
   - Balance tracking

4. **Blockchain** (`catecoin/blockchain.py`)
   - Chain of blocks
   - Transaction validation
   - Mining and consensus
   - Balance calculation

### Security Features

- **ECDSA Digital Signatures**: Transactions are cryptographically signed
- **Proof-of-Work**: Mining requires computational work
- **Hash Chaining**: Each block contains hash of previous block
- **Transaction Validation**: All transactions are validated before inclusion

## 📊 API Reference

### Create Wallet
```http
POST /wallet/create
```
Response:
```json
{
    "message": "Wallet created successfully",
    "wallet": {
        "address": "abc123...",
        "public_key": "def456...",
        "private_key": "ghi789...",
        "balance": 0.0
    }
}
```

### Create Transaction
```http
POST /transaction
Content-Type: application/json

{
    "sender_address": "abc123...",
    "recipient_address": "def456...",
    "amount": 10.0,
    "private_key": "ghi789..."
}
```

### Mine Block
```http
GET /mine/<miner-address>
```

## 🔍 CLI Commands

| Command | Description | Example |
|---------|-------------|---------|
| `create-blockchain` | Create new blockchain | `create-blockchain --difficulty 4 --reward 10` |
| `create-wallet` | Create new wallet | `create-wallet` |
| `import-wallet` | Import from private key | `import-wallet <private-key>` |
| `balance` | Check balance | `balance --address <address>` |
| `send` | Send CateCoin | `send <recipient> <amount>` |
| `mine` | Mine pending transactions | `mine` |
| `chain` | Show blockchain info | `chain` |
| `transactions` | Show transaction history | `transactions --address <address>` |
| `save` | Save blockchain to file | `save <filename>` |
| `load` | Load blockchain from file | `load <filename>` |

## 🧪 Testing

The test suite covers:
- Wallet creation and key management
- Transaction creation and signing
- Block mining and validation
- Blockchain integrity
- Balance calculations
- Serialization/deserialization
- Complete workflow integration

## 🔒 Security Considerations

**⚠️ Important Security Notes:**

1. **Private Keys**: Never share your private keys. They control access to your CateCoin.
2. **Wallet Storage**: Use secure methods to store wallet files.
3. **Network Security**: This is a demonstration implementation. Use proper security measures in production.
4. **Encryption**: Wallet files use simple encoding. Implement proper encryption for production use.
5. **Validation**: Always validate transactions and blocks before accepting them.

## 🚧 Limitations

- **No Network**: Currently single-node only (no P2P networking)
- **Simple Consensus**: Basic proof-of-work implementation
- **No UTXO**: Simple balance-based system (not UTXO-based like Bitcoin)
- **Limited Scale**: Designed for educational/demonstration purposes
- **No Smart Contracts**: Simple transaction system only

## 🛠️ Development

### Project Structure
```
catecoin/
├── __init__.py          # Package initialization
├── block.py             # Block implementation
├── blockchain.py        # Blockchain logic
├── transaction.py       # Transaction handling
├── wallet.py           # Wallet management
├── api.py              # REST API
└── cli.py              # Command-line interface

main.py                 # Main entry point
test_catecoin.py        # Test suite
requirements.txt        # Dependencies
README.md              # Documentation
```

### Adding Features
1. Fork the repository
2. Create a feature branch
3. Implement your changes
4. Add tests
5. Submit a pull request

## 📄 License

This project is open source and available under the MIT License.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📞 Support

For issues and questions:
- Create an issue in the repository
- Check the documentation
- Review the test cases for examples

---

**🐱 Happy mining with CateCoin!**