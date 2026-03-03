from reedsolo import RSCodec

# RS(255, 223), 32 parity symbols
rs = RSCodec(32)

def encode_with_rs(packet):
    """
    Add Reed-Solomon FEC
    
    Args:
        packet: bytes, CCSDS packet
        
    Returns:
        bytes: packet + RS parity
    """
    encoded = rs.encode(packet)
    return encoded

def decode_with_rs(received_packet):

    try:
        decoded = rs.decode(received_packet)
        return bytes(decoded[0])
    except Exception as e:
        print(f"RS decode failed: {e}")
        return None