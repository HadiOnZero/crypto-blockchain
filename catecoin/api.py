from flask import Flask, request, jsonify
from .blockchain import Blockchain
from .wallet import Wallet
from .transaction import Transaction
import json

app = Flask(__name__)

# Initialize blockchain
blockchain = Blockchain(difficulty=4, mining_reward=10.0)

# Store wallets in memory (in production, use proper database)
wallets = {}

@app.route('/')
def home():
    """Home endpoint"""
    return jsonify({
        "message": "Welcome to CateCoin Blockchain API",
        "version": "1.0.0",
        "endpoints": {
            "GET /": "This help message",
            "GET /chain": "Get blockchain",
            "GET /balance/<address>": "Get balance for address",
            "POST /transaction": "Create new transaction",
            "GET /mine/<address>": "Mine pending transactions",
            "POST /wallet/create": "Create new wallet",
            "GET /wallet/<address>": "Get wallet info",
            "GET /transactions/<address>": "Get transaction history"
        }
    })

@app.route('/chain', methods=['GET'])
def get_chain():
    """Get the entire blockchain"""
    chain_data = []
    for block in blockchain.chain:
        chain_data.append(block.to_dict())
    
    return jsonify({
        "chain": chain_data,
        "length": len(blockchain.chain),
        "pending_transactions": len(blockchain.pending_transactions),
        "is_valid": blockchain.is_chain_valid()
    })

@app.route('/balance/<address>', methods=['GET'])
def get_balance(address):
    """Get balance for a specific address"""
    try:
        balance = blockchain.get_balance(address)
        return jsonify({
            "address": address,
            "balance": balance
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 400

@app.route('/transaction', methods=['POST'])
def create_transaction():
    """Create a new transaction"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['sender_address', 'recipient_address', 'amount', 'private_key']
        for field in required_fields:
            if field not in data:
                return jsonify({"error": f"Missing required field: {field}"}), 400
        
        # Create sender wallet from private key
        sender_wallet = Wallet(private_key=data['private_key'])
        
        # Create transaction
        transaction = blockchain.create_transaction(
            sender_wallet=sender_wallet,
            recipient_address=data['recipient_address'],
            amount=float(data['amount'])
        )
        
        # Add transaction to blockchain
        if blockchain.add_transaction(transaction):
            return jsonify({
                "message": "Transaction created successfully",
                "transaction": transaction.to_dict()
            })
        else:
            return jsonify({"error": "Transaction validation failed"}), 400
            
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        return jsonify({"error": f"Transaction creation failed: {str(e)}"}), 500

@app.route('/mine/<address>', methods=['GET'])
def mine_block(address):
    """Mine pending transactions"""
    try:
        if not blockchain.pending_transactions:
            return jsonify({"error": "No pending transactions to mine"}), 400
        
        # Mine pending transactions
        new_block = blockchain.mine_pending_transactions(address)
        
        return jsonify({
            "message": "Block mined successfully",
            "block": new_block.to_dict(),
            "miner_reward": blockchain.mining_reward,
            "new_balance": blockchain.get_balance(address)
        })
        
    except Exception as e:
        return jsonify({"error": f"Mining failed: {str(e)}"}), 500

@app.route('/wallet/create', methods=['POST'])
def create_wallet():
    """Create a new wallet"""
    try:
        wallet = Wallet()
        
        # Store wallet (in production, use proper storage)
        wallets[wallet.address] = wallet
        
        return jsonify({
            "message": "Wallet created successfully",
            "wallet": {
                "address": wallet.address,
                "public_key": wallet.public_key,
                "private_key": wallet.private_key,
                "balance": wallet.balance
            },
            "warning": "Save your private key securely. It cannot be recovered if lost!"
        })
        
    except Exception as e:
        return jsonify({"error": f"Wallet creation failed: {str(e)}"}), 500

@app.route('/wallet/<address>', methods=['GET'])
def get_wallet(address):
    """Get wallet information"""
    try:
        if address in wallets:
            wallet = wallets[address]
            return jsonify({
                "address": wallet.address,
                "public_key": wallet.public_key,
                "balance": blockchain.get_balance(address)
            })
        else:
            # Return balance even if wallet not in memory
            balance = blockchain.get_balance(address)
            return jsonify({
                "address": address,
                "balance": balance,
                "note": "Wallet not found in memory, showing blockchain balance"
            })
            
    except Exception as e:
        return jsonify({"error": str(e)}), 400

@app.route('/transactions/<address>', methods=['GET'])
def get_transactions(address):
    """Get transaction history for an address"""
    try:
        transactions = blockchain.get_transaction_history(address)
        
        # Convert transactions to dict format
        transaction_list = [tx.to_dict() for tx in transactions]
        
        return jsonify({
            "address": address,
            "transactions": transaction_list,
            "count": len(transactions)
        })
        
    except Exception as e:
        return jsonify({"error": str(e)}), 400

@app.route('/validate', methods=['GET'])
def validate_chain():
    """Validate the blockchain"""
    try:
        is_valid = blockchain.is_chain_valid()
        
        return jsonify({
            "is_valid": is_valid,
            "chain_length": len(blockchain.chain),
            "pending_transactions": len(blockchain.pending_transactions)
        })
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

def run_api(host='0.0.0.0', port=5000, debug=False):
    """
    Run the CateCoin API server
    
    Args:
        host: Host to bind to
        port: Port to bind to
        debug: Debug mode
    """
    print(f"Starting CateCoin API server on {host}:{port}")
    print(f"Blockchain difficulty: {blockchain.difficulty}")
    print(f"Mining reward: {blockchain.mining_reward} CateCoin")
    
    app.run(host=host, port=port, debug=debug)

if __name__ == '__main__':
    run_api(debug=True)