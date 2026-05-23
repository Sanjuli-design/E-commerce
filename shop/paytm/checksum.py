import base64
import hashlib
import random
import string

from Crypto.Cipher import AES


IV = "@@@@&&&&####$$$$"
BLOCK_SIZE = 16


# =========================
# PAD
# =========================

def pad(data):

    length = BLOCK_SIZE - (len(data) % BLOCK_SIZE)

    return data + (chr(length) * length)


# =========================
# UNPAD
# =========================

def unpad(data):

    if not data:
        return data

    return data[:-ord(data[-1])]


# =========================
# ENCRYPT
# =========================

def encrypt(data, key):

    data = pad(data)

    cipher = AES.new(
        key.encode("utf-8"),
        AES.MODE_CBC,
        IV.encode("utf-8")
    )

    encrypted = cipher.encrypt(
        data.encode("utf-8")
    )

    return base64.b64encode(encrypted).decode("utf-8")


# =========================
# DECRYPT
# =========================

def decrypt(enc_data, key):

    enc_data = base64.b64decode(enc_data)

    cipher = AES.new(
        key.encode("utf-8"),
        AES.MODE_CBC,
        IV.encode("utf-8")
    )

    decrypted = cipher.decrypt(enc_data)

    decrypted = decrypted.decode("utf-8")

    return unpad(decrypted)


# =========================
# RANDOM STRING
# =========================

def generateRandomString(length):

    return ''.join(

        random.choice(

            string.ascii_uppercase +
            string.ascii_lowercase +
            string.digits

        )

        for _ in range(length)

    )


# =========================
# PARAM STRING
# =========================

def getStringByParams(params):

    params_string = []

    for key in sorted(params.keys()):

        value = params[key]

        if value == "null" or value is None:

            value = ""

        params_string.append(str(value))

    return '|'.join(params_string)


# =========================
# HASH
# =========================

def calculateHash(params, salt):

    final_string = "{}|{}".format(params, salt)

    hash_string = hashlib.sha256(

        final_string.encode()

    ).hexdigest()

    hash_string += salt

    return hash_string


# =========================
# CHECKSUM
# =========================

def calculateChecksum(params, key, salt):

    hash_string = calculateHash(params, salt)

    return encrypt(hash_string, key)


# =========================
# GENERATE SIGNATURE
# =========================

def generateSignature(params, key):

    if isinstance(params, dict):

        params = getStringByParams(params)

    salt = generateRandomString(4)

    return calculateChecksum(params, key, salt)


# =========================
# VERIFY SIGNATURE
# =========================

def verifySignature(params, key, checksum):

    if "CHECKSUMHASH" in params:

        del params["CHECKSUMHASH"]

    if isinstance(params, dict):

        params = getStringByParams(params)

    paytm_hash = decrypt(checksum, key)

    salt = paytm_hash[-4:]

    calculated_hash = calculateHash(params, salt)

    return paytm_hash == calculated_hash