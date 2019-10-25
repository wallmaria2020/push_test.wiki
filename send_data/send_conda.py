from send_s3 import upload_s3
import argparse
if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--filename')
    args = parser.parse_args()
    filename = args.filename
    upload_s3(filename, 'home/'+filename)
