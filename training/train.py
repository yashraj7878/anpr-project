from ultralytics import YOLO

model = YOLO("yolov8n.pt")  # nano = fastest

model.train(
    data="../dataset/data.yaml",
    epochs=25,
    imgsz=416,
    batch=4,
    device="cpu",
    name="plate_model"
)
