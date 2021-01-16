# Video preprocessing tools

##  crop face

### requiements
- PIL
- opencv
- dlib
- matplotlib

### usage

- `vid_simple_crop.py`

```
python vid_simple_crop.py input_dir output_dir resolution [--mirror_padding]
```

If you set `resolution` to `-1`, you can skip resizing process. If you add `--mirror_padding` option, images are mirror padded.
You get 2 outputs in output_dir: cropped videos and graphs of dlib detect score.