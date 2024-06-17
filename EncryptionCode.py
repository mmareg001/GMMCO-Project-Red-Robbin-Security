import random

def encryptVar(Var):
    all_characters = [chr(i) for i in range(32,127)]
    encodeKey = random.randint(100,999)
    holdVal = 363136731
    encryptedVar = str(encodeKey)
    for char in Var:
        emplacementVal = holdVal % (encodeKey*encodeKey)
        emplacementVal += all_characters.index(char)
        emplacementVal %= len(all_characters)
        encryptedVar += all_characters[int(emplacementVal)]
        holdVal = int(holdVal/encodeKey*(encodeKey/2*212))
    return encryptedVar

def decryptVar(encryptedVar):
    all_characters = [chr(i) for i in range(32,127)]
    encodeKey = int(encryptedVar[0]+encryptedVar[1]+encryptedVar[2])
    encryptedVar = encryptedVar[3:]
    decryptedVar = ""
    holdVal = 363136731
    for char in encryptedVar:
        emplacementVal = holdVal % (encodeKey*encodeKey)
        emplacementVal = all_characters.index(char) - emplacementVal
        emplacementVal %= len(all_characters)
        decryptedVar += all_characters[int(emplacementVal)]
        holdVal = int(holdVal/encodeKey*(encodeKey/2*212))
    return decryptedVar