from PIL import Image
import time
from algorithms.LempelZiv import decode_lz

def decompress_image(input_path, output_path):
    """
    decompress image from binary file
    """
    # load text and convert to bits
    bit_string = read_bytes_to_bits(input_path)
    #print('loaded file')

    # read metadata, including formatting tree
    metadata, bit_string = read_metadata(bit_string)
    escape_idx = find_escape_string(bit_string)
    huffman_start = time.time()
    tree = read_huffman_tree(bit_string[:escape_idx])
    huffman_time = time.time() - huffman_start
    #print('read metadata')
    
    # decompress with reverse lempel-ziv
    bit_string = bit_string[escape_idx+32+metadata[2]:]
    lz_start = time.time()
    colors = decode_lz(bit_string, tree)
    lz_time = time.time() - lz_start
    #print('decompressed colors')

    # write to image and save
    save_image(colors, metadata[:2], output_path)
    #print('saved decompressed image')

    return huffman_time, lz_time


def read_bytes_to_bits(input_path):
    """
    byte data -> bits
    """
    with open(input_path, 'rb') as file:
        byte_data = file.read()
        return ''.join([format(b, '08b') for b in byte_data])


def read_metadata(bit_string):
    """
    read and reformat metadata
    """
    comma = format(ord(','), '08b')
    metadata = []
    current_bytes = ""

    for i in range(0, len(bit_string), 8):
        byte = bit_string[i:i+8]
        if byte == comma:
            if len(current_bytes) == 0:
                pass
            metadata.append(int(current_bytes, 2))
            if len(metadata) == 3:
                return metadata, bit_string[i+8:]
            current_bytes = ""
        else:
            current_bytes += byte

    raise RuntimeError("cannot read metadata")


def find_escape_string(bit_string):
    """
    locate escape bit string that marks end of tree string
    """
    escape = ''.join([format(b, '08b') for b in b'\xAA\xBB\xCC\xDD'])

    for i in range(0, len(bit_string), 8):
        if bit_string[i:i+32] == escape:
            return i

    return -1


def read_huffman_tree(bit_string):
    """
    Read huffman tree from data
    """
    opening = format(ord('('), '08b')
    closing = format(ord(')'), '08b')
    # if bit string is exactly 3 bits, it must be a color, so return rgb
    if len(bit_string) == 24:
        return tuple(int(bit_string[i:i+8], 2) for i in range(0, 24, 8))

    # otherwise, split children and parse each individually without surrounding parentheses
    idx = find_child_split(bit_string)
    left_child = strip_parentheses(bit_string[:idx])
    right_child = strip_parentheses(bit_string[idx:])

    return (read_huffman_tree(left_child), read_huffman_tree(right_child))


def find_child_split(bit_string):
    """
    find index of split between children
    """
    opening = format(ord('('), '08b')
    closing = format(ord(')'), '08b')

    # if left child has no parenthesis, assume it uses 3 bits
    if bit_string[:8] != opening:
        return 24

    # search for closing parenthesis of left child
    count = 0
    for i in range(0, len(bit_string), 8):
        byte = bit_string[i:i+8]
        if byte == opening:
            count += 1
        elif byte == closing:
            count -= 1
            if count == 0:
                return i+8

    # if there is at least one opening parenthesis and fewer closing parentheses, formatting must be incorrect
    if count != 0:
        raise ValueError("Huffman string has incorrect parenthesis formatting")


def strip_parentheses(bit_string):
    """
    lose outer parentheses as bits
    """
    # strip opening parenthesis if present
    if bit_string[:8] == format(ord('('), '08b'):
        bit_string = bit_string[8:]

    # strip closing parenthesis if present
    if bit_string[-8:] == format(ord(')'), '08b'):
        bit_string = bit_string[:-8]

    # return bit string without outer parentheses
    return bit_string


def save_image(colors, dims, path):
    """
    save image as file
    """
    image = Image.new(mode="RGB", size=dims)
    image.putdata(colors)
    image.save(path, format="jpeg")