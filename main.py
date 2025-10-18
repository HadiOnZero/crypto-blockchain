#!/usr/bin/env python3
"""
CateCoin - Main Application Entry Point
A simple blockchain cryptocurrency implementation in Python
"""

import sys
import argparse
from catecoin.cli import main as cli_main
from catecoin.api import run_api

def print_banner():
    """Print CateCoin banner"""
    banner = """
╔══════════════════════════════════════════════════════════════╗
║                        CATCOIN v1.0.0                        ║
║                                                              ║
║    🐱 A Simple Blockchain Cryptocurrency Implementation 🐱   ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
    """
    print(banner)

def main():
    """Main entry point"""
    print_banner()
    
    parser = argparse.ArgumentParser(
        description='CateCoin - Blockchain Cryptocurrency',
        epilog='Example: python main.py --cli or python main.py --api'
    )
    
    parser.add_argument(
        '--cli', 
        action='store_true', 
        help='Run in CLI mode'
    )
    
    parser.add_argument(
        '--api', 
        action='store_true', 
        help='Run in API mode'
    )
    
    parser.add_argument(
        '--host', 
        default='0.0.0.0', 
        help='API host (default: 0.0.0.0)'
    )
    
    parser.add_argument(
        '--port', 
        type=int, 
        default=5000, 
        help='API port (default: 5000)'
    )
    
    parser.add_argument(
        '--debug', 
        action='store_true', 
        help='Enable debug mode'
    )
    
    args = parser.parse_args()
    
    if args.cli:
        print("🖥️  Starting CateCoin CLI...")
        cli_main()
    elif args.api:
        print("🌐 Starting CateCoin API server...")
        run_api(host=args.host, port=args.port, debug=args.debug)
    else:
        print("❌ Please specify --cli or --api mode")
        print("💡 Use --help for more information")
        sys.exit(1)

if __name__ == '__main__':
    main()