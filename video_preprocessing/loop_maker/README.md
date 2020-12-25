#loop_maker
## loop動画の作成

引数

- 入力動画のパス(必須)
- side_frames：動画の最初と最後で類似フレームの探す範囲。default=200
- output_length_sec：出力動画の秒数。出力動画は、1ループ分の動画が指定した秒数になるよう繰り返されたもの。指定しない場合は1ループ分の動画を出力。

```bash
# 実行例
python loop_maker.py [動画のパス] --side_frames 200 --output_length_sec 30
```
