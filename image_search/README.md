# make a image directory by google_images_download

### requiements
- google_images_download
- argparse

### usage

- `name2images.py`

```
python name2images.py keywords [--limit, -l] [--output, -o]
```

You can specify multiple keywords by separating them with " , "

ex) 石坂浩二,和泉元彌

If you enclose keywords in " ", can include spaces.

ex) "市川海老蔵 (11代目)"


If you add `--limit` option, you can set a number of download images.

If you add `--output` option, you can set a output directory.