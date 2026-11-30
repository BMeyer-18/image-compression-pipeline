from Compression import compress_image
from Decompression import decompress_image

# COMPRESS
in_path = "./data/dog.JPEG"
out_path = "./data/dog_compressed.bin"
decompressed_path = "data/dog_decompressed.jpeg"
k = 3

print("BEGINNING COMPRESSION")
compress_image(in_path, out_path, k)

# DECOMPRESS
print("\nBEGINNING DECOMPRESSION")
decompress_image(out_path, decompressed_path)