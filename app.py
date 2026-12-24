import io
import json
import torch
import torch.nn as nn
from torchvision import models, transforms
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from PIL import Image

with open("classes.json") as f:
    classes = json.load(f)

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

normalize = transforms.Normalize(
    [0.485, 0.456, 0.406],
    [0.229, 0.224, 0.225]
)
eval_tf = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    normalize
])

class CNN(nn.Module):
    def __init__(self, num_classes):
        super().__init__()
        self.features = nn.Sequential(
            nn.Conv2d(3, 32, 3, padding=1), nn.BatchNorm2d(32), nn.ReLU(), nn.MaxPool2d(2),
            nn.Conv2d(32, 64, 3, padding=1), nn.BatchNorm2d(64), nn.ReLU(), nn.MaxPool2d(2),
            nn.Conv2d(64, 128, 3, padding=1), nn.BatchNorm2d(128), nn.ReLU(), nn.MaxPool2d(2),
            nn.Conv2d(128, 256, 3, padding=1), nn.BatchNorm2d(256), nn.ReLU(), nn.MaxPool2d(2),
            nn.AdaptiveAvgPool2d(4)
        )
        self.classifier = nn.Sequential(
            nn.Flatten(), nn.Linear(256 * 4 * 4, 256),
            nn.ReLU(), nn.Dropout(0.5), nn.Linear(256, num_classes)
        )

    def forward(self, x):
        return self.classifier(self.features(x))

cnn = CNN(len(classes))
cnn.load_state_dict(torch.load("cnn.pth", map_location=device))
cnn.to(device).eval()

vgg16 = models.vgg16(weights=None)
vgg16.classifier[6] = nn.Linear(4096, len(classes))
vgg16.load_state_dict(torch.load("vgg16.pth", map_location=device))
vgg16.to(device).eval()

nets = {"cnn": cnn, "vgg16": vgg16}
app = FastAPI()

@app.post("/predict")
def predict(file: UploadFile = File(...), model_name: str = Form(...)):
    if model_name not in nets:
        raise HTTPException(400, "model_name must be cnn or vgg16")

    try:
        image = Image.open(io.BytesIO(file.file.read())).convert("RGB")
    except Exception:
        raise HTTPException(400, "Invalid image file")

    with torch.no_grad():
        output = nets[model_name](eval_tf(image).unsqueeze(0).to(device))
        probabilities = output.softmax(1)[0]

    index = int(probabilities.argmax())
    return {"class": classes[index], "confidence": float(probabilities[index])}
