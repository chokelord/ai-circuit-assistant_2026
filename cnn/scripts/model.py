"""A compact image composition classifier, NOT a hole-coordinate detector."""
import torch
from torch import nn

LABELS = ["empty", "resistor_only", "led_only", "resistor_and_led"]
INPUT_SIZE = (160, 120)  # width, height

class TinyCircuitCNN(nn.Module):
    def __init__(self, num_classes=4):
        super().__init__()
        self.features = nn.Sequential(
            nn.Conv2d(3, 16, 3, padding=1), nn.BatchNorm2d(16), nn.ReLU(inplace=True), nn.MaxPool2d(2),
            nn.Conv2d(16, 32, 3, padding=1), nn.BatchNorm2d(32), nn.ReLU(inplace=True), nn.MaxPool2d(2),
            nn.Conv2d(32, 64, 3, padding=1), nn.BatchNorm2d(64), nn.ReLU(inplace=True), nn.MaxPool2d(2),
            nn.Conv2d(64, 96, 3, padding=1), nn.BatchNorm2d(96), nn.ReLU(inplace=True), nn.AdaptiveAvgPool2d((3, 4)),
        )
        self.classifier = nn.Sequential(nn.Flatten(), nn.Linear(96*3*4, 128), nn.ReLU(inplace=True), nn.Dropout(.3), nn.Linear(128,num_classes))

    def forward(self, x):
        return self.classifier(self.features(x))
