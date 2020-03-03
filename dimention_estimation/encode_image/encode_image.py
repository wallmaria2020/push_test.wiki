import argparse
import os
import shutil
import time

import torch
import torch.nn as nn
import torch.nn.parallel
import torch.backends.cudnn as cudnn
import torch.optim
import torch.utils.data
import torchvision.transforms as transforms
import torchvision.datasets as datasets
from model import vgg
import numpy as np
from tqdm import tqdm
if __name__ == '__main__':

    parser = argparse.ArgumentParser()
    parser.add_argument('--dataset_dir', type=str)
    args = parser.parse_args()
    dataset_dir = args.dataset_dir
    normalize = transforms.Normalize(mean=[0.485, 0.456, 0.406],
                                     std=[0.229, 0.224, 0.225])
    data_transform = transforms.Compose([
        transforms.Resize((256, 256)),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406],
                             std=[0.229, 0.224, 0.225])
    ])
    celeba_dataset = datasets.ImageFolder(root=dataset_dir,
                                           transform=data_transform)

    dataset_loader = torch.utils.data.DataLoader(celeba_dataset,
                                             batch_size=64, shuffle=True,
                                             num_workers=4)
    for i, data in enumerate(tqdm(dataset_loader)):
        image, _ = data
        image = image.cuda()
        encoder = vgg()
        features = encoder(image)
        features = features.cpu().detach().numpy()
        if i == 0:
            celeba_features = features
        else:
            celeba_features = np.vstack((celeba_features, features))
    print(celeba_features.shape)
    np.save('vgg_features.npy', celeba_features)
