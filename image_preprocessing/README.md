# Image preprocessing tools

##  crop face and rotate

### requiements
- PIL
- opencv
- dlib

### usage

- `simple_crop.py`

```
python simple_crop.py input_dir output_dir resolution [--mirror_padding]
```

If you set `resolution` to `-1`, you can skip resizing process. If you add `--mirror_padding` option, images are mirror padded.

## resize oversize images

### requiements
- PIL

### usage
- `resize_square.py`

```
python resize_square.py image_dir image_out_dir resolution
```

## split by size

### requiements
- PIL

### usage
- `size_split.py`

```
python size_split.py input_dir output_dir split_size
```
