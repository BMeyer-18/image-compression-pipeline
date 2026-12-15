import matplotlib.pyplot as plt
import pandas as pd

def plot_results(path):
    """
    Analyze and generate plots of benchmark data, generated from Main

    Args:
        path (str): path to the benchmarks.csv file
    """
    # read data
    data = pd.read_csv(path)

    # calculate additional metrics
    data["BinCompressionRatio"] = data["OriginalSize"] / data["BinSize"]
    data["ImgCompressionRatio"] = data["OriginalSize"] / data["DecompressedSize"]
    data["TotalTime"] = data["CompressionTime"] + data["DecompressionTime"]

    # plot overall runtimes vs k
    plt.figure()
    plt.plot(data["k"], data["CompressionTime"], '.-', label="Compression")
    plt.plot(data["k"], data["DecompressionTime"], '.-', label="Decompression")
    plt.plot(data["k"], data["TotalTime"], '.-', label="Total")
    plt.legend()
    plt.title('Runtime vs Number of Colors')
    plt.xlabel('Number of Colors')
    plt.ylabel('Time (s)')
    plt.xscale('log')
    plt.yscale('log')
    plt.savefig('./graphs/runtime.png')

    # plot compression runtimes vs k
    plt.figure()
    plt.plot(data["k"], data["KMeansTime"], '.-', label='K-Means Clustering')
    plt.plot(data["k"], data["HuffmanTreeTime"], '.-', label='Huffman Building')
    plt.plot(data["k"], data["HuffmanEncodingTime"], '.-', label='Huffman Encoding')
    plt.plot(data["k"], data["LZEncodingTime"], '.-', label='Lempel-Ziv')
    plt.plot(data["k"], data["CompressionTime"], '.--', label='Overall')
    plt.legend(loc=3)
    plt.title('Compression Runtime vs Number of Colors')
    plt.xlabel('Number of Colors')
    plt.ylabel('Time (s)')
    plt.xscale('log')
    plt.yscale('log')
    plt.savefig('./graphs/comp_runtime.png')

    # plot decompression runtimes vs k
    plt.figure()
    plt.plot(data["k"], data["HuffmanDecodingTime"], '.-', label='Huffman Decoding')
    plt.plot(data["k"], data["LZDecodingTime"], '.-', label='Lempel-Ziv')
    plt.plot(data["k"], data["DecompressionTime"], '.--', label='Overall')
    plt.legend(loc=3)
    plt.title('Decompression Runtime vs Number of Colors')
    plt.xlabel('Number of Colors')
    plt.ylabel('Time (s)')
    plt.xscale('log')
    plt.yscale('log')
    plt.savefig('./graphs/decomp_runtime.png')

    # plot compression ratios vs k
    plt.figure()
    plt.plot(data["k"], data["BinCompressionRatio"], '.-', label="Binary")
    plt.plot(data["k"], data["ImgCompressionRatio"], '.-', label="Image")
    plt.plot([0, 300], [1, 1], 'k-', linewidth=0.5)
    plt.legend()
    plt.title('Compression Ratio vs Number of Colors')
    plt.xlabel('Number of Colors')
    plt.ylabel('Compression Ratio')
    plt.xscale('log')
    plt.yscale('log')
    plt.xlim((1.5, 150))
    plt.savefig('./graphs/compression.png')

    # plot loss vs k
    plt.figure()
    plt.plot(data["k"], data["Loss"], '.-')
    plt.title('Loss vs Number of Colors')
    plt.xlabel('Number of Colors')
    plt.ylabel('Loss')
    plt.xscale('log')
    plt.yscale('log')
    plt.savefig('./graphs/loss.png')


if __name__ == "__main__":
    plot_results('./data/benchmarks.csv')