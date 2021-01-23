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
python vid_simple_crop.py input_dir output_dir resolution [--mirror_padding] [--track] [--detect_score]
```

- If you set `resolution` to `-1`, you can skip resizing process. 
- If you add `--mirror_padding` option, images are mirror padded.
- If you add `--track` option, vidios tracking face center are outputted.
- If you add `--detect_score` option, videos and socre graphs which show face detecting likelihood, are outputeed.
