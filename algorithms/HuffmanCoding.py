import numpy as np

def build_huffman_tree(freqs):
    """
    Builds a Huffman tree based on frequencies of each color.
    The process is described in great detail in the Methodology of the README.

    Args:
        freqs (dict): The frequency of each color's occurance in the image. A larger
        frequency will wind up toards the top of the tree, and vice versa. The key
        is the color as a tuple, and the value is the frequency as an integer.

    Returns:
        (tuple): A tuple of tuples representing a Huffman Tree. Each tuple has two elements,
        representing an internal node with no value and two children. The exceptions are the
        leaves, which have 3 values each, for the R, G, and B components of a color. 
    """
    tree = list(freqs.keys())
    while len(tree) > 1:
        tree.sort(key=lambda val: freqs[val])
        right = tree.pop(0)
        left = tree.pop(0)
        branch = (left, right)
        freqs[branch] = freqs[left] + freqs[right]
        del freqs[left], freqs[right]
        tree.append(branch)
    return tree[0]


def get_huffman_codes(tree, values):
    """
    Performs an all-hitting depth-first search through the tree to get all Huffman Codes for all
    colors present in compressed image as a dictionary.

    Args:
        tree (tuple): Tuple of tuples of tuples representing the Huffman Tree

        values (np.ndarray): Matrix containing all colors present in the compressed image, in
        order of label (such that a color's index is its label)
    
    Returns:
        (dict): A dictionary mapping integer labels to string Huffman Codes (as bit strings)
    """
    codes = {}
    for i in range(len(tree)):
        if len(tree[i]) == 3:
            # if the tuple is a color, record its code
            label = int(np.where((values == tree[i]).all(axis=1))[0][0])
            codes[label] = f"{i}"
        else:
            # if the tuple is a subtree, search deeper and add 1s/0s
            subcodes = get_huffman_codes(tree[i], values)
            for key in subcodes.keys():
                subcodes[key] = f"{i}{subcodes[key]}"
            codes |= subcodes
    return codes