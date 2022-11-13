import logging
from main import detect_animal
import cv2
from pathlib import Path

alert_classes = ["monkey"]
test_dir = Path("../test")
output_dir = Path("../Result")
if not output_dir.exists():
    output_dir.mkdir(parents=True, exist_ok=True)
for img_path in test_dir.iterdir():
    if img_path.is_file() and img_path.suffix == ".jpg":
        print(f"processing {img_path}")
        frame = cv2.imread(str(img_path))
        status, output = detect_animal(frame=frame, alert_classes=alert_classes)
        if status:
            print(f"{output['results']}")
        cv2.imwrite(str(output_dir.joinpath(f"out_{img_path.name}")),cv2.cvtColor(output["annotated_frame"], cv2.COLOR_BGR2RGB))
        # cv2.imshow("Output", )
