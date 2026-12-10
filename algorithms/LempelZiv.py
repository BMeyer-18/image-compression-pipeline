from math import ceil, log2
import numpy as np

def encode_lz(labels, codes):
    """
    encode labels with lempel ziv
    """
    # initialize variables, starting with first label
    sequences = [(labels[0],)]
    sequence_set = set((labels[0],))
    bit_string = codes[labels[0]]

    # iterate from second label onward, keeping track of new sequences where they appear
    current_sequence = []
    for label in labels[1:]:
        current_sequence.append(label)
        seq_tuple = tuple(current_sequence)
        if seq_tuple not in sequence_set:
            reference = 0
            if len(current_sequence) > 1:
                reference = sequences.index(seq_tuple[:-1]) + 1
            sequences.append(seq_tuple)
            sequence_set.add(seq_tuple)
            bit_string += format(reference, f'0{ceil(log2(len(sequences)))}b')
            bit_string += codes[label]
            current_sequence = []

    # add to bit string if a repeated combo is present in current_sequence
    if len(current_sequence) > 0:
        bit_string += format(sequences.index(tuple(current_sequence)) + 1, f'0{ceil(log2(len(sequences) + 1))}b')

    padding = (8 - len(bit_string)%8)%8
    bit_string = padding*'0' + bit_string

    return bit_string, padding


def decode_lz(bit_string, tree):
    """
    decode lempel ziv string
    """
    # parse first color and add to list of sequences
    first_color, first_length = search_huffman_tree(tree, bit_string)
    sequences = [(), (first_color,)]
    bit_string = bit_string[first_length:]

    # add each successive reference sequence and new character to the list
    while len(bit_string) > 0:
        # read reference bits and find the sequence being referenced
        ref_bits = ceil(log2(len(sequences)))
        ref_seq = sequences[int(bit_string[:ref_bits], 2)]

        # if all that's left is a reference code, just use the reference code and add to sequences
        if len(bit_string) == ref_bits:
            sequences.append(ref_seq)
            break

        # get new color from huffman tree and add to sequences
        color, length = search_huffman_tree(tree, bit_string[ref_bits:])
        sequences.append((*ref_seq, color))
        bit_string = bit_string[ref_bits+length:]

    # return flattened list of colors
    return list(sum(sequences, ()))


def search_huffman_tree(tree, code):
    """
    Search through huffman tree, return color and length of used code
    """
    if len(tree) == 3:
        return tree, 0
    if len(code) == 0:
        return None, -1

    tree = tree[int(code[0])]
    color, length = search_huffman_tree(tree, code[1:])
    return color, length+1


def decode_no_lz(bit_string, tree):
    """
    decode lempel ziv string
    """
    # parse first color and add to list of sequences
    colors = []
    while len(bit_string) > 0:
        color, length = search_huffman_tree(tree, bit_string)
        colors.append(color)
        bit_string = bit_string[length:]

    return colors