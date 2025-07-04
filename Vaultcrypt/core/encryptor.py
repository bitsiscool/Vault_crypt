from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
import os
import secrets
import random
import string

# Constants
KEY_LENGTH = 32         # AES-256
SALT_SIZE = 16          # 128-bit salt
IV_SIZE = 16            # 128-bit IV
CHUNK_SIZE = 64 * 1024  # 64KB chunks
#magnaticstrangler
def derive_key(password: str, salt: bytes) -> bytes:
    """Derive AES key from password using PBKDF2-HMAC-SHA256."""
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=KEY_LENGTH,
        salt=salt,
        iterations=200_000,
        backend=default_backend()
    )
    return kdf.derive(password.encode())

def shred_and_delete(file_path: str):
    """Securely shred a file using DoD 3-pass and delete it."""
    try:
        length = os.path.getsize(file_path)

        # Pass 1: overwrite with 0xFF
        with open(file_path, 'r+b') as f:
            f.seek(0)
            f.write(b'\xFF' * length)
            f.flush()
            f.seek(0)

            # Pass 2: overwrite with 0x00
            f.write(b'\x00' * length)
            f.flush()
            f.seek(0)

            # Pass 3: overwrite with random data
            f.write(os.urandom(length))
            f.flush()

        # Truncate to random 10–50 bytes
        with open(file_path, 'ab') as f:
            f.truncate(random.randint(10, 50))

        # Rename to garbage name
        dir_name = os.path.dirname(file_path)
        random_name = ''.join(random.choices(string.ascii_letters + string.digits, k=12)) + ".trash"
        new_path = os.path.join(dir_name, random_name)
        os.rename(file_path, new_path)

        # Delete the renamed file
        os.remove(new_path)
        print(f"[INFO] File securely shredded and deleted: {file_path}")

    except Exception as e:
        print(f"[ERROR] Shredding failed: {e}")

def encrypt_file(file_path: str, password: str, output_path: str, destroy_original: bool = False):
    """Encrypts a file using AES-256 and optional shredding."""
    salt = secrets.token_bytes(SALT_SIZE)
    iv = secrets.token_bytes(IV_SIZE)
    key = derive_key(password, salt)

    cipher = Cipher(algorithms.AES(key), modes.CFB(iv), backend=default_backend())
    encryptor = cipher.encryptor()

    try:
        with open(file_path, 'rb') as f_in, open(output_path, 'wb') as f_out:
            f_out.write(salt + iv)  # Write salt + IV to beginning of file
            while chunk := f_in.read(CHUNK_SIZE):
                f_out.write(encryptor.update(chunk))
            f_out.write(encryptor.finalize())

        print(f"[INFO] File encrypted successfully: {output_path}")

        if destroy_original:
            shred_and_delete(file_path)

    except Exception as e:
        print(f"[ERROR] Encryption failed: {e}")

def decrypt_file(encrypted_path: str, password: str, output_path: str):
    """Decrypt a file using AES-256."""
    try:
        with open(encrypted_path, 'rb') as f_in:
            salt = f_in.read(SALT_SIZE)
            iv = f_in.read(IV_SIZE)
            key = derive_key(password, salt)

            cipher = Cipher(algorithms.AES(key), modes.CFB(iv), backend=default_backend())
            decryptor = cipher.decryptor()

            with open(output_path, 'wb') as f_out:
                while chunk := f_in.read(CHUNK_SIZE):
                    f_out.write(decryptor.update(chunk))
                f_out.write(decryptor.finalize())

        print(f"[INFO] File decrypted successfully: {output_path}")

    except Exception as e:
        print(f"[ERROR] Decryption failed: {e}")


