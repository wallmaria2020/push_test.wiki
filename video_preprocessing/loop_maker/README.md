#loop_maker
## loop動画の作成

引数
1. loop動画作成
- 入力動画のパス(必須)
- output_dir : 動画を出力したいディレクトリへのパス (defalt='.')
- side_frames：動画の最初と最後で類似フレームの探す範囲。(default=200)
- output_length_sec：出力動画の秒数。出力動画は、1ループ分の動画が指定した秒数になるよう繰り返されたもの。指定しない場合は1ループ分の動画を出力。
- interpolate : ループ動画を作らずに補完だけ行いたい場合のフラグ (default=Flase)
- only_make_loop : 補完なしのループ動画を作りたい場合のフラグ (default=Flase)
2. loop動画のつなぎ目補完 (rife)
- gpu_id : 使用するgpuのid (default=0)
- UHD : 4k以上の動画を入力する場合のフラグ (default=Flase)
- fps : 出力動画のfps (default=30)
- ext : 出力動画の拡張子 (default=mp4)
- exp : 補完具合の調整 : 値を大きくするほど，補完のために生成されるフレームが2^expで増える (default=1)
- loop_in_mid : 動画の後半-補完部分-動画の前半 という構成にしたいときのフラグ (default=Flase : 動画の前半-動画の後半-補完部分)

```bash
# 実行例
python loop_maker.py [動画のパス] --side_frames 200 --output_length_sec 30 --exp 3
```

## Note
RIFEの重みが壊れていたり，cloneできないなら,

https://drive.google.com/file/d/11l8zknO1V5hapv2-Ke4DG9mHyBomS0Fc/view

からダウンロードして，train_logの中に置く．