# GoogleDrive データ転送ツール
ローカル上のDataGridのGoogleDriveに転送したいフォルダと、GoogleDrive上の送信先になるフォルダを指定することでデータの転送を行います。

## 使い方
```
python send_googledrive.py --dir_name [local dir path] --google_dir_name [GoogleDrive dir path]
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

デフォルトではdgridの共有ドライブである"Biz-Dev"の"Dev-Data"ディレクトリに対して送信するようになっています。

## 注意事項
- send_googledrive.pyと同じディレクトリに、google driveの認証情報を設定した"settings.yaml"が無いと動かない。
- google_dir_nameで指定するドライブ上のディレクトリは既存のものでないといけない。
- 指定されたドライブ上のディレクトリ内に同じ名前のディレクトリがあっても、上書き保存はされずに毎回新しく保存される。
