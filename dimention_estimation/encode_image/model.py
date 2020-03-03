import torch.nn.functional as F
from torchvision.models import vgg16
import torch

class vgg(torch.nn.Module):
    def __init__(self):
        super().__init__()

        self.vgg16 = vgg16(pretrained=True).cuda(7).eval()


    def forward(self, image):
        features = self.vgg16(image)

        return features
