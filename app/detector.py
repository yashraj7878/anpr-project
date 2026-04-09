from ultralytics import YOLO

model = YOLO("C:/Users/yashr/Desktop/anpr-project/best.pt")

def detect(frame):
    results = model(frame)[0]

    plates=[]
    for box in results.boxes:
        if float(box.conf[0]) < 0.25:
            continue

        x1,y1,x2,y2 = map(int, box.xyxy[0])
        plates.append((x1,y1,x2,y2))

        print("Detected boxes:", len(plates))
    return plates
