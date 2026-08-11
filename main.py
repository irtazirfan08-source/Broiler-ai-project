from fastapi import FastAPI, File, UploadFile, Form
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import torch
from PIL import Image
import io
from torchvision import transforms
from model import BroilerMultimodalModel

app = FastAPI(title="Broiler Disease AI Prediction API")

# Allow React/Next.js frontend cross-origin requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize PyTorch Multimodal Model
model = BroilerMultimodalModel(num_symptom_features=4, num_disease_classes=5)
model.eval()

# Preprocessing pipeline for incoming necropsy images
img_transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
])

# PDF Reference Mapping for Control Strategies
DISEASE_CLASSES = ["Gizzard Erosion", "Airsacculitis", "Coccidiosis", "Ascites", "Healthy"]
CONTROL_STRATEGIES = {
    "Gizzard Erosion": "Check feed toxin levels, biogenic amine reduction, manage C. perfringens risk.",
    "Airsacculitis": "Improve ventilation, assess vaccination schedule, reduce ammonia levels.",
    "Coccidiosis": "Administer anticoccidial medication, improve litter management.",
    "Ascites": "Adjust lighting program, lower energy density in feed, improve air flow.",
    "Healthy": "Maintain standard biosecurity and feeding routines."
}

@app.get("/")
def health_check():
    return {"status": "online", "message": "Broiler AI Prediction Server is running!"}

@app.post("/predict-multimodal")
async def predict_multimodal(
    age: int = Form(...),
    bile_score: int = Form(...),
    gizzard_score: int = Form(...),
    feed_passage: int = Form(...),
    image: UploadFile = File(...)
):
    # 1. Process uploaded image
    image_bytes = await image.read()
    pil_image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    img_tensor = img_transform(pil_image).unsqueeze(0)  # Shape: [1, 3, 224, 224]

    # 2. Process tabular symptom scores
    tab_tensor = torch.tensor([[float(age), float(bile_score), float(gizzard_score), float(feed_passage)]], dtype=torch.float32)

    # 3. Model Inference
    with torch.no_grad():
        output = model(img_tensor, tab_tensor)
        predicted_class_idx = torch.argmax(output, dim=1).item()

    predicted_disease = DISEASE_CLASSES[predicted_class_idx]
    strategy = CONTROL_STRATEGIES.get(predicted_disease, "Consult veterinary expert.")

    return {
        "disease": predicted_disease,
        "severity": f"Score {gizzard_score}" if gizzard_score > 0 else "Low",
        "control_strategy": strategy
    }

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)