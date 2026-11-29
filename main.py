from Compression import compress_image
from Decompression import decompress_image

# COMPRESS
in_path = "./data/gradient.jpg"
out_path = "./data/grad_compressed.bin"
decompressed_path = "data/grad_decompressed.png"
k = 3
compress_image(in_path, out_path, k)

# DECOMPRESS
decompress_image(out_path, decompressed_path)