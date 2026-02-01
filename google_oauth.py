"""
Google OAuth Token Manager
Securely stores and manages Google OAuth tokens with encryption
"""

import os
import json
from cryptography.fernet import Fernet
from pathlib import Path
from datetime import datetime
from typing import Optional, Dict, Any


class TokenManager:
    """Securely store and manage Google OAuth tokens"""

    def __init__(self, tokens_file: str = "google_tokens.json"):
        """
        Initialize token manager

        Args:
            tokens_file: Path to store encrypted tokens

        Raises:
            ValueError: If ENCRYPTION_KEY not set in environment
        """
        self.tokens_file = Path(tokens_file)
        self.encryption_key = os.getenv("ENCRYPTION_KEY")

        if not self.encryption_key:
            raise ValueError(
                "ENCRYPTION_KEY not set in .env\n"
                "Generate one with: python -c \"import secrets; print(secrets.token_hex(32))\""
            )

        try:
            self.cipher = Fernet(self.encryption_key.encode())
        except Exception as e:
            raise ValueError(f"Invalid ENCRYPTION_KEY format: {e}")

    def save_tokens(self, user_email: str, tokens: Dict[str, Any]) -> bool:
        """
        Save tokens securely (encrypted)

        Args:
            user_email: User's email address
            tokens: Dictionary with access_token, refresh_token, etc.

        Returns:
            True if successful, False otherwise
        """
        try:
            # Load existing tokens
            all_tokens = self._load_all_tokens()

            # Encrypt tokens
            token_json = json.dumps(tokens)
            encrypted = self.cipher.encrypt(token_json.encode()).decode()

            # Store with metadata
            all_tokens[user_email] = {
                "encrypted_token": encrypted,
                "created_at": datetime.now().isoformat(),
                "email": user_email
            }

            # Save to file
            with open(self.tokens_file, "w") as f:
                json.dump(all_tokens, f, indent=2)

            print(f"✅ Tokens saved for {user_email}")
            return True

        except Exception as e:
            print(f"❌ Error saving tokens: {e}")
            return False

    def get_tokens(self, user_email: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve tokens (decrypted)

        Args:
            user_email: User's email address

        Returns:
            Dictionary with tokens, or None if not found
        """
        try:
            all_tokens = self._load_all_tokens()

            if user_email not in all_tokens:
                print(f"⚠️  No tokens found for {user_email}")
                return None

            encrypted_token = all_tokens[user_email]["encrypted_token"]
            token_json = self.cipher.decrypt(encrypted_token.encode()).decode()

            tokens = json.loads(token_json)
            print(f"✅ Tokens retrieved for {user_email}")
            return tokens

        except Exception as e:
            print(f"❌ Error loading tokens: {e}")
            return None

    def has_tokens(self, user_email: str) -> bool:
        """Check if tokens exist for user"""
        all_tokens = self._load_all_tokens()
        return user_email in all_tokens

    def get_all_users(self) -> list:
        """Get list of all authenticated users"""
        all_tokens = self._load_all_tokens()
        return list(all_tokens.keys())

    def delete_tokens(self, user_email: str) -> bool:
        """
        Delete stored tokens

        Args:
            user_email: User's email address

        Returns:
            True if successful, False otherwise
        """
        try:
            all_tokens = self._load_all_tokens()

            if user_email in all_tokens:
                del all_tokens[user_email]

                with open(self.tokens_file, "w") as f:
                    json.dump(all_tokens, f, indent=2)

                print(f"✅ Tokens deleted for {user_email}")
                return True
            else:
                print(f"⚠️  No tokens found for {user_email}")
                return False

        except Exception as e:
            print(f"❌ Error deleting tokens: {e}")
            return False

    def update_tokens(self, user_email: str, tokens: Dict[str, Any]) -> bool:
        """
        Update existing tokens (for refresh)

        Args:
            user_email: User's email address
            tokens: Updated token dictionary

        Returns:
            True if successful, False otherwise
        """
        try:
            all_tokens = self._load_all_tokens()

            if user_email not in all_tokens:
                print(f"⚠️  No existing tokens for {user_email}, creating new ones")
                return self.save_tokens(user_email, tokens)

            # Encrypt updated tokens
            token_json = json.dumps(tokens)
            encrypted = self.cipher.encrypt(token_json.encode()).decode()

            # Update
            all_tokens[user_email]["encrypted_token"] = encrypted
            all_tokens[user_email]["updated_at"] = datetime.now().isoformat()

            # Save
            with open(self.tokens_file, "w") as f:
                json.dump(all_tokens, f, indent=2)

            print(f"✅ Tokens updated for {user_email}")
            return True

        except Exception as e:
            print(f"❌ Error updating tokens: {e}")
            return False

    def _load_all_tokens(self) -> Dict[str, Any]:
        """Load all stored tokens from file"""
        if not self.tokens_file.exists():
            return {}

        try:
            with open(self.tokens_file, "r") as f:
                return json.load(f)
        except Exception as e:
            print(f"⚠️  Error reading tokens file: {e}")
            return {}


# Convenience function for singleton pattern
_token_manager: Optional[TokenManager] = None


def get_token_manager() -> TokenManager:
    """Get or create token manager instance"""
    global _token_manager
    if _token_manager is None:
        _token_manager = TokenManager()
    return _token_manager
