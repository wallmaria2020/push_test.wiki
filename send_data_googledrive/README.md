# GoogleDrive データ転送ツール
ローカル上の転送したいフォルダと、GoogleDrive上の送信先になるフォルダを指定することでデータの転送を行います。

送信、受信の両方で、ディレクトリの構造は保存されます。

※2020/10/6時点で、ライブラリに修正が必要

```
/home/[user name]/anaconda3/lib/python3.7/site-packages/pydrive/files.py
235行目からの()内にsupportsTeamDrives=Trueを追加
```

## 使い方

1つのディレクトリに"settings.yaml"、"search_googledrive.py"、"send_googledrive.py"(送信)、"receive_googledrive.py"(受信)を揃えてください。

初めて使う場合、ブラウザで認証を行う必要があります(.pyのいずれかを実行すると勝手に認証ページを開いてくれます)。

一度認証を行うと、"credentials.json"が生成されて、それ以降の手作業での認証が不要になります。

### アップロード
```
python send_googledrive.py --local_dir_name [local path] --google_drive_path [GoogleDrive path]

ex) python send_googledrive.py --local_dir_name send_data_test --google_drive_path Dev-Data
```

デフォルトでは、データグリッドのチームドライブ"Biz-Dev"内の"Dev-Data"ディレクトリ直下に対して送信するようになっています。

- 注意事項
    - google_drive_pathで指定するドライブ上のディレクトリは既存のものでないといけない。
    - 現状では指定されたドライブ上のディレクトリ内に同じ名前のディレクトリがあっても、上書き保存はされずに毎回新しく保存されてしまう。
    - 中身が空のファイルは無視される。

### ダウンロード
```
python receive_googledrive.py --local_dir_name [local path] --google_drive_path [GoogleDrive path]

ex) python receive_googledrive.py --local_dir_name receive_test --google_drive_path Dev-Data/send_data_test
```

デフォルトでは、データグリッドのチームドライブ"Biz-Dev"内の"Dev-Data"ディレクトリを再帰的に受信するようになっています。

### 送信先のドライブを変更したい場合
送信先ドライブを変更する際には、新しいOAuthクライアントを作成し、"settings.yaml"を修正してください。

また、"search_googledrive.py"の46行目から始まるdictの中身を修正する必要があります。

対象ドライブがチームドライブの場合は、'driveId'を新しいドライブIDに変更してください(ドライブIDはそのドライブを開いたときのURLの最後のブロック)。

個人ドライブの場合は、'q'以外の項目を全てコメントアウトしてください。

## 依存関係  
pydrive==1.3.1
```
conda install -c conda-forge pydrive
```
python==3.7での動作を確認しています。
