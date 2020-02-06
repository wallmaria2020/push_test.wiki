概要: 
tfeventsファイルに含まれる画像データを間引くことでtfeventsファイルの容量を減らす

requirment: 
 - tensorflow==1.14 
 - tqdm 

使い方:
> python reduce_all_tfevents.py dirname

dirname: 削除したいtfeventsファイルが含まれるディレクトリ名

動作: 
dirname以下にあるtfeventsファイル全てについて以下が行われる
- ファイルに含まれる画像情報を一部を除いて削除
- 残されるのは、学習stepが0%, 10%, ..., 90%, 100%時点のもの
- 新たな情報が削減されたtfeventsファイルを作成し、古いtfeventsファイルを削除
