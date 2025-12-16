#!/usr/bin/env python3
"""
Hybrid Encryption System - Encryption Module
Combines RSA-2048 and AES-256 for secure message encryption
"""

import rsa
import os
import pickle
import json
from datetime import datetime
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend


class HybridEncryption:
    """Main class for hybrid encryption operations"""
    
    def __init__(self):
        self.backend = default_backend()
    
    def generate_rsa_keys(self, key_size=2048):
        """Generate RSA key pair"""
        print(f"⏳ Generating RSA-{key_size} keys...")
        pubkey, privkey = rsa.newkeys(key_size, poolsize=8)
        print(f"✓ RSA-{key_size} keys generated successfully!")
        return pubkey, privkey
    
    def generate_aes_key(self):
        """Generate 256-bit AES key"""
        return os.urandom(32)  # 256-bit key
    
    def save_keys(self, pubkey, privkey, key_dir="keys"):
        """Save RSA keys to files"""
        # Create keys directory if it doesn't exist
        os.makedirs(key_dir, exist_ok=True)
        
        # Save RSA keys
        with open(f"{key_dir}/public_key.pkl", 'wb') as f:
            pickle.dump(pubkey, f)
        
        with open(f"{key_dir}/private_key.pkl", 'wb') as f:
            pickle.dump(privkey, f)
        
        print(f"✓ RSA keys saved in '{key_dir}/' directory")
        print(f"  - Public key: {key_dir}/public_key.pkl")
        print(f"  - Private key: {key_dir}/private_key.pkl")
    
    def pad_message(self, data):
        """Apply PKCS7 padding to data"""
        padding_length = 16 - (len(data) % 16)
        return data + bytes([padding_length] * padding_length)
    
    def aes_encrypt(self, message, aes_key):
        """Encrypt message using AES-256-ECB"""
        cipher = Cipher(algorithms.AES(aes_key), modes.ECB(), backend=self.backend)
        encryptor = cipher.encryptor()
        
        # Pad and encrypt
        padded_message = self.pad_message(message.encode('utf-8'))
        encrypted_data = encryptor.update(padded_message) + encryptor.finalize()
        
        return encrypted_data
    
    def rsa_encrypt(self, data, pubkey):
        """Encrypt data using RSA"""
        return rsa.encrypt(data, pubkey)
    
    def hybrid_encrypt(self, message, pubkey):
        """
        Hybrid encryption: AES for message, RSA for AES key
        
        Steps:
        1. Generate random AES key
        2. Encrypt message with AES
        3. Encrypt AES key with RSA
        """
        print("\n🔐 Starting hybrid encryption process...")
        
        # Step 1: Generate AES key
        aes_key = self.generate_aes_key()
        print("  ✓ AES-256 key generated")
        
        # Step 2: Encrypt message with AES
        aes_encrypted_message = self.aes_encrypt(message, aes_key)
        print("  ✓ Message encrypted with AES-256-ECB")
        
        # Step 3: Encrypt AES key with RSA
        rsa_encrypted_aes_key = self.rsa_encrypt(aes_key, pubkey)
        print("  ✓ AES key encrypted with RSA-2048")
        
        print("✓ Hybrid encryption complete!")
        
        return aes_encrypted_message, rsa_encrypted_aes_key, aes_key
    
    def save_encrypted_data(self, aes_encrypted_message, rsa_encrypted_aes_key, 
                          filename="encrypted_data.json"):
        """Save encrypted data to JSON file"""
        data = {
            "encrypted_message": aes_encrypted_message.hex(),
            "encrypted_aes_key": rsa_encrypted_aes_key.hex(),
            "encryption_method": "AES-256-ECB + RSA-2048",
            "timestamp": datetime.now().isoformat()
        }
        
        with open(filename, 'w') as f:
            json.dump(data, f, indent=4)
        
        print(f"✓ Encrypted data saved to: {filename}")


def main():
    """Main program loop"""
    print("╔" + "═" * 48 + "╗")
    print("║" + " " * 10 + "🔐 HYBRID ENCRYPTION SYSTEM 🔐" + " " * 7 + "║")
    print("╚" + "═" * 48 + "╝")
    
    crypto = HybridEncryption()
    
    while True:
        print("\n" + "─" * 50)
        print("Choose an option:")
        print("─" * 50)
        print("1. Generate new keys and encrypt")
        print("2. Use existing keys to encrypt")
        print("3. AES-only encryption")
        print("4. RSA-only encryption")
        print("5. Exit")
        print("─" * 50)
        
        choice = input("\nYour choice (1-5): ").strip()
        
        if choice == '1':
            # Generate new keys and encrypt
            print("\n📝 OPTION 1: Generate New Keys and Encrypt")
            print("─" * 50)
            
            pubkey, privkey = crypto.generate_rsa_keys()
            crypto.save_keys(pubkey, privkey)
            
            message = input("\n💬 Enter message to encrypt: ")
            
            aes_encrypted, rsa_encrypted_key, aes_key = crypto.hybrid_encrypt(message, pubkey)
            
            crypto.save_encrypted_data(aes_encrypted, rsa_encrypted_key)
            
            print(f"\n{'='*50}")
            print("📊 ENCRYPTION SUMMARY")
            print(f"{'='*50}")
            print(f"Original message: {message}")
            print(f"Message length: {len(message)} characters")
            print(f"\nAES encrypted message (first 50 chars):")
            print(f"  {aes_encrypted.hex()[:50]}...")
            print(f"\nRSA encrypted AES key (first 50 chars):")
            print(f"  {rsa_encrypted_key.hex()[:50]}...")
            print(f"\n⚠️  IMPORTANT: Keep your AES key safe!")
            print(f"AES key (hex): {aes_key.hex()}")
            print(f"{'='*50}")
            
        elif choice == '2':
            # Use existing keys
            print("\n📝 OPTION 2: Use Existing Keys")
            print("─" * 50)
            
            try:
                with open("keys/public_key.pkl", 'rb') as f:
                    pubkey = pickle.load(f)
                print("✓ Public key loaded successfully")
                
                message = input("\n💬 Enter message to encrypt: ")
                
                aes_encrypted, rsa_encrypted_key, aes_key = crypto.hybrid_encrypt(message, pubkey)
                
                crypto.save_encrypted_data(aes_encrypted, rsa_encrypted_key)
                
                print(f"\n{'='*50}")
                print("📊 ENCRYPTION SUMMARY")
                print(f"{'='*50}")
                print(f"Original message: {message}")
                print(f"\nAES encrypted message (first 50 chars):")
                print(f"  {aes_encrypted.hex()[:50]}...")
                print(f"\nRSA encrypted AES key (first 50 chars):")
                print(f"  {rsa_encrypted_key.hex()[:50]}...")
                print(f"{'='*50}")
                
            except FileNotFoundError:
                print("❌ Keys not found!")
                print("💡 Please generate keys first (Option 1)")
        
        elif choice == '3':
            # AES-only encryption
            print("\n📝 OPTION 3: AES-Only Encryption")
            print("─" * 50)
            
            message = input("\n💬 Enter message to encrypt with AES: ")
            aes_key = crypto.generate_aes_key()
            
            encrypted_data = crypto.aes_encrypt(message, aes_key)
            
            print(f"\n{'='*50}")
            print("📊 AES ENCRYPTION SUMMARY")
            print(f"{'='*50}")
            print(f"Original message: {message}")
            print(f"AES Key (hex): {aes_key.hex()}")
            print(f"Encrypted data (hex): {encrypted_data.hex()}")
            print(f"{'='*50}")
            
            # Save to file
            with open("aes_encrypted.json", 'w') as f:
                json.dump({
                    "encrypted_message": encrypted_data.hex(),
                    "aes_key": aes_key.hex(),
                    "encryption_method": "AES-256-ECB",
                    "timestamp": datetime.now().isoformat()
                }, f, indent=4)
            
            print("✓ AES encrypted data saved to: aes_encrypted.json")
        
        elif choice == '4':
            # RSA-only encryption
            print("\n📝 OPTION 4: RSA-Only Encryption")
            print("─" * 50)
            
            pubkey, privkey = crypto.generate_rsa_keys()
            crypto.save_keys(pubkey, privkey)
            
            message = input("\n💬 Enter message to encrypt with RSA: ")
            
            try:
                encrypted_data = crypto.rsa_encrypt(message.encode('utf-8'), pubkey)
                
                print(f"\n{'='*50}")
                print("📊 RSA ENCRYPTION SUMMARY")
                print(f"{'='*50}")
                print(f"Original message: {message}")
                print(f"Encrypted data (hex): {encrypted_data.hex()}")
                print(f"{'='*50}")
                
                # Save to file
                with open("rsa_encrypted.json", 'w') as f:
                    json.dump({
                        "encrypted_message": encrypted_data.hex(),
                        "encryption_method": "RSA-2048",
                        "timestamp": datetime.now().isoformat()
                    }, f, indent=4)
                
                print("✓ RSA encrypted data saved to: rsa_encrypted.json")
                
            except OverflowError:
                print("\n❌ ERROR: Message is too long for RSA encryption!")
                print("💡 RSA can only encrypt small amounts of data.")
                print("   Please use hybrid encryption (Option 1) for longer messages.")
        
        elif choice == '5':
            print("\n👋 Thank you for using the Hybrid Encryption System!")
            print("Stay secure! 🔒")
            break
            
        else:
            print("\n❌ Invalid choice! Please enter a number between 1 and 5.")


if __name__ == "__main__":
    main()