from google_images_download import google_images_download   #importing the library
import argparse
import os

parser = argparse.ArgumentParser(description="")
parser.add_argument("keywords", type=str, help="search keywords")	
parser.add_argument("--limit", "-l", type=int, help="limit of download images")
parser.add_argument("--output", "-o", type=str, help="output directly")

args = parser.parse_args()

def main():
    response = google_images_download.googleimagesdownload()   #class instantiation
    
    limit = 20
    if type(args.limit) != type(None):
        limit = args.limit
    
    output_path = os.getcwd()
    if type(args.output) != type(None):
        output_path = args.output
    
    print(limit, output_path)
    
    arguments = {"keywords":args.keywords,"limit":limit,"output_directory":output_path,"print_urls":True}   #creating list of arguments
    response.download(arguments)   #passing the arguments to the function
    
if __name__ == "__main__":
    main()