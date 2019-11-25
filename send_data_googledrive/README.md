# GoogleDrive データ転送ツール
ローカル上のDataGridのGoogleDriveに転送したいフォルダと、GoogleDrive上の送信先になるフォルダを指定することでデータの転送を行います。

## 使い方
```
python send_googledrive.py --dir_name /path/to/your/folder --google_dir_name FolderName(GoogleDrive)
```
上記のコマンドを実行してください  
ただし、初めて使う場合は一度ブラウザで認証を行う必要があります。GoogleDriveの指示に従って認証を行なってください。  

## 依存関係  
pydrive==1.3.1
```
conda install -c conda-forge pydrive
```
python==3.6での動作を確認しています。

## 挙動について
--dir_nameで指定したローカルのフォルダ上にあるファイル、フォルダについて再帰的に元の構造を保ったままGoogleDrive上にアップロードします。 
このとき、中身のない空のファイルについては無視されます。
