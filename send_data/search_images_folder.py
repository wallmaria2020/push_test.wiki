import os
import sys
import argparse


def Is_target_path(limit_num, file_lists):
    #print(file_lists)
    img_paths = [img_path for img_path in file_lists 
        if os.path.splitext(os.path.basename(img_path))[1] == ".png" 
        or os.path.splitext(os.path.basename(img_path))[1] == ".jpg"]

    # for img_path in file_lists:
    #     print(os.path.splitext(os.path.basename(img_path))[1])
    # print(img_paths)

    if len(img_paths) > int(limit_num):
        return True
    else:
        return False


def main(root_path, limit_num):

    output_paths = []
    root_path = os.path.abspath(root_path)
    file_paths = os.listdir(root_path)

    search_paths = [os.path.join(root_path, fold_path) for fold_path in file_paths 
        if fold_path[0] != "."
        and fold_path != "anaconda3"
        and fold_path != "dg_util"
        and fold_path != "send_data"
        and fold_path != "send_data_completed"
        and fold_path != "send_data_sample"
        and os.path.isdir(os.path.join(root_path, fold_path))]

    for search_path in search_paths:

        tmp_list = os.listdir(search_path)

        if Is_target_path(limit_num, [file_path for file_path in tmp_list if os.path.isfile(os.path.join(search_path ,file_path))]):
            output_paths.append(search_path)
        else:
            search_paths.extend([os.path.join(search_path ,add_path) 
                for add_path in tmp_list if os.path.isdir(os.path.join(search_path ,add_path)) and add_path[0] != "."])

    output_txt = "send_data_list.txt"
    with open(output_txt, mode='w') as f:
        f.write("\n".join(output_paths))

if __name__ == "__main__":

    parser = argparse.ArgumentParser()
    parser.add_argument('--limit_num', '--limit-num', default=100)
    parser.add_argument('--path', default='/home/ubuntu')
    args = parser.parse_args() 
    main(args.path, args.limit_num)
