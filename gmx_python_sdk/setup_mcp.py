#!/usr/bin/env python3
"""
Setup script for GMX Trading MCP Server
Helps configure the environment and verify installation
"""

import os
import sys
import yaml
import subprocess
from pathlib import Path


def print_header(text):
    """Print a formatted header"""
    print("\n" + "="*60)
    print(f"  {text}")
    print("="*60 + "\n")


def check_python_version():
    """Check if Python version is compatible"""
    print_header("Checking Python Version")
    version = sys.version_info
    print(f"Python version: {version.major}.{version.minor}.{version.micro}")
    
    if version.major < 3 or (version.major == 3 and version.minor < 10):
        print("❌ Python 3.10 or higher is required")
        return False
    
    print("✅ Python version is compatible")
    return True


def install_dependencies():
    """Install required dependencies"""
    print_header("Installing Dependencies")
    
    requirements_file = Path(__file__).parent / "requirements-mcp.txt"
    
    if not requirements_file.exists():
        print("❌ requirements-mcp.txt not found")
        return False
    
    try:
        print("Installing packages from requirements-mcp.txt...")
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", "-r", str(requirements_file)
        ])
        print("✅ Dependencies installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install dependencies: {e}")
        return False


def check_config_file():
    """Check if config.yaml is properly set up"""
    print_header("Checking Configuration")
    
    config_file = Path(__file__).parent / "config.yaml"
    
    if not config_file.exists():
        print("❌ config.yaml not found")
        return False
    
    try:
        with open(config_file, 'r') as f:
            config = yaml.safe_load(f)
        
        # Check required fields
        issues = []
        
        if 'rpcs' not in config:
            issues.append("Missing 'rpcs' section")
        elif config['rpcs'].get('arbitrum') == 'arbitrum_rpc':
            issues.append("RPC URL not configured (still shows 'arbitrum_rpc')")
        
        if 'private_key' not in config:
            issues.append("Missing 'private_key'")
        elif config['private_key'] == 'private_key':
            issues.append("Private key not configured")
        
        if 'user_wallet_address' not in config:
            issues.append("Missing 'user_wallet_address'")
        elif config['user_wallet_address'] == 'user_wallet_address':
            issues.append("Wallet address not configured")
        
        if issues:
            print("⚠️  Configuration issues found:")
            for issue in issues:
                print(f"   - {issue}")
            print("\nPlease edit config.yaml with your details:")
            print("   - RPC URL (or use default)")
            print("   - Your wallet address")
            print("   - Your private key (⚠️  NEVER share or commit this!)")
            return False
        
        print("✅ Configuration file is properly set up")
        return True
        
    except Exception as e:
        print(f"❌ Error reading config.yaml: {e}")
        return False


def test_imports():
    """Test if all required modules can be imported"""
    print_header("Testing Imports")
    
    modules = [
        ('mcp.server', 'MCP SDK'),
        ('web3', 'Web3.py'),
        ('yaml', 'PyYAML'),
        ('pandas', 'Pandas'),
        ('numpy', 'NumPy'),
    ]
    
    all_ok = True
    for module_name, display_name in modules:
        try:
            __import__(module_name)
            print(f"✅ {display_name} - OK")
        except ImportError:
            print(f"❌ {display_name} - NOT FOUND")
            all_ok = False
    
    return all_ok


def create_sample_env_file():
    """Create a sample .env file for sensitive data"""
    print_header("Creating Sample Environment File")
    
    env_sample = """# GMX Trading MCP Server - Environment Variables
# Copy this to .env and fill in your actual values
# NEVER commit .env to version control!

# Arbitrum RPC URL (or use a public one)
ARBITRUM_RPC=https://arbitrum.meowrpc.com

# Avalanche RPC URL
AVALANCHE_RPC=https://api.avax.network/ext/bc/C/rpc

# Your wallet private key (KEEP THIS SECRET!)
PRIVATE_KEY=your_private_key_here

# Your wallet address
WALLET_ADDRESS=0xYourWalletAddressHere
"""
    
    env_file = Path(__file__).parent / ".env.sample"
    try:
        with open(env_file, 'w') as f:
            f.write(env_sample)
        print(f"✅ Created {env_file}")
        print("   Copy to .env and fill in your values")
        return True
    except Exception as e:
        print(f"❌ Failed to create .env.sample: {e}")
        return False


def print_next_steps():
    """Print next steps for the user"""
    print_header("Next Steps")
    
    print("1. Configure your settings in config.yaml:")
    print("   - Add your RPC URL (or use the default)")
    print("   - Add your wallet address")
    print("   - Add your private key (⚠️  keep this secure!)")
    print()
    print("2. Test the MCP server:")
    print("   python mcp_server.py")
    print()
    print("3. Configure Claude Desktop:")
    print("   - Open Claude Desktop settings")
    print("   - Add the MCP server configuration from mcp_config.json")
    print()
    print("4. Start trading with your AI assistant!")
    print()
    print("📚 For detailed instructions, see README_MCP.md")
    print()


def main():
    """Main setup function"""
    print("\n" + "="*60)
    print("  GMX Trading MCP Server - Setup")
    print("="*60)
    
    # Run setup steps
    steps = [
        ("Python Version Check", check_python_version),
        ("Install Dependencies", install_dependencies),
        ("Test Imports", test_imports),
        ("Check Configuration", check_config_file),
        ("Create Sample Env File", create_sample_env_file),
    ]
    
    results = []
    for step_name, step_func in steps:
        try:
            result = step_func()
            results.append((step_name, result))
        except Exception as e:
            print(f"❌ Error in {step_name}: {e}")
            results.append((step_name, False))
    
    # Print summary
    print_header("Setup Summary")
    
    for step_name, result in results:
        status = "✅" if result else "❌"
        print(f"{status} {step_name}")
    
    all_passed = all(result for _, result in results)
    
    if all_passed:
        print("\n🎉 Setup completed successfully!")
    else:
        print("\n⚠️  Some steps failed. Please review the errors above.")
    
    print_next_steps()


if __name__ == "__main__":
    main()
