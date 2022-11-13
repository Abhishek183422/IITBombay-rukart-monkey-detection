#TODO Setup logger, autostart service, notification in separate thread,
#  licensing, retry camera connect and retry notification logic,  configurability, snooze option etc

import logging
from vidgear.gears import CamGear
import cv2
import time
from collections import deque
import datetime

from object_locator import ObjectLocator 

#TODO: update classnames and model weight file
DETECTION_THRESHOLD = 0.1
class_names = []
alert_classes = ["monkey"]
with open('model_dir/model1/labelmap.txt') as f:
    class_names = f.readlines()
class_names = [c.strip() for c in class_names]

print(f"CLASS NAMES: {class_names}")
cfg_locator = { 
    "model_path":'model_dir/model1/monkey-detect.tflite',
    "class_names":class_names,
    }
obj_locator = ObjectLocator(cfg=cfg_locator)

class Frame_Result:
    def __init__(self, status, output) -> None:
        self.status = status
        self.output = output
        self.timestamp = datetime.datetime.now().strftime('%d-%m-%Y %H:%M:%S')
    
    def __repr__(self) -> str:
        mystr = f"""
        RESULT: {self.status}
        TIME: {self.timestamp}
        DESCRIPTION: {self.output["results"]}
        """
        return mystr



HISTORY_SIZE = 50
history_queue = deque(maxlen=HISTORY_SIZE)
ROBUSTNESS_THRESH = 0.5

DELAY = 0 #delay once the alert has been raised
#TODO
SNOOZE_DELAY = 50 #dynamic user defined snooze delay

# open any valid video stream(for e.g `myvideo.avi` file)
#TODO check with usbcam
INPUT_TYPE = "OFFLINE_VIDEO"



def detect_animal(frame, alert_classes = []):
    status = False
    output = {}
    results, detection_result_image = obj_locator.run_odt_and_draw_results(
              frame,
              threshold=DETECTION_THRESHOLD,
              is_draw=True
          )
    output = {
        "results":results,
        "annotated_frame":detection_result_image
    }
    for cl in alert_classes:
        if len(results[cl]) > 0:
            status=True
            break
    # print(f"DEBUG: results {results}")
    return status, output

def update_queue(result_obj):
    # if max_length is defined then if the queue is full 
    # then append will automatically do the popleft
    history_queue.append(result_obj)
    



#check for robustness of result
def check_for_alert():
    shouldRaiseAlert = False
    alert_obj = None
    if len(history_queue) == history_queue.maxlen:
        positive_cnt = 0
        for r_obj in history_queue:
            if r_obj.status:
                alert_obj = r_obj
                positive_cnt = positive_cnt + 1
        if positive_cnt > ROBUSTNESS_THRESH*history_queue.maxlen:
            shouldRaiseAlert = True
    return shouldRaiseAlert, alert_obj

# push in notification queue send it in separate thread 
# and keep retrying till successful or timeout
#TODO write to port
def send_notification(data):
    print(f"Sending notification {data}")
    return status

def empty_queue():
    history_queue.clear()
    
def snooze_for_x(t):
    time.sleep(t)


if __name__=="__main__":

    if INPUT_TYPE == "STREAM_URL":
        stream = CamGear(   
                            source="https://www.youtube.com/watch?v=AyLPAznOBy0",
                            THREADED_QUEUE_MODE=False, 
                            logging=True, 
                            stream_mode=True
                            ).start()
    elif "OFFLINE_VIDEO":
        stream = CamGear(   
                        source="../monkey1.mp4", 
                        THREADED_QUEUE_MODE=True, 
                        logging=True, 
                        stream_mode=False
                        ).start()
        pass


    cv2.namedWindow("Output", cv2.WINDOW_NORMAL)
    cv2.resizeWindow("Output",600,600)
    frame_cnt = 0
    while True:
        key = cv2.waitKey(1) & 0xFF
        if key == ord("q"):
            break
        frame = stream.read()
        if frame is None:
            continue
        frame_cnt = frame_cnt + 1
        status, output = detect_animal(frame=frame, alert_classes=alert_classes)
        if status:
            print(f"{frame_cnt}: {status}: {output['results']}")
        result_obj = Frame_Result(status=status, output=output)
        update_queue(result_obj)
        shouldRaiseAlert, alert_obj = check_for_alert()
        if shouldRaiseAlert:
            empty_queue()
            send_notification(alert_obj)
            snooze_for_x(DELAY)
        cv2.imshow("Output", cv2.cvtColor(result_obj.output["annotated_frame"], cv2.COLOR_RGB2BGR))


    cv2.destroyAllWindows()
    stream.stop()