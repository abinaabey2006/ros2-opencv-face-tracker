import rclpy
from rclpy.node import Node
import cv2

class DirectFaceTracker(Node):
    def __init__(self):
        super().__init__('direct_face_tracker')
        
        # 1. Connect directly to the camera (Bypassing the publisher node)
        self.cap = cv2.VideoCapture(2)
        
        # Force the hardware to 640x480 immediately
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        
        # 2. Setup the AI
        self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        self.clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
        
        # 3. Create a timer to run the tracking loop at a steady 15 FPS
        self.timer = self.create_timer(1.0 / 15.0, self.track_face)
        
        self.get_logger().info('Ultimate Fast Tracker active! Press Ctrl+C to stop.')

    def track_face(self):
        # Read directly from the hardware
        ret, frame = self.cap.read()
        if not ret:
            return
            
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        gray = self.clahe.apply(gray)

        # Fast Haar parameters
        faces = self.face_cascade.detectMultiScale(
            gray, 
            scaleFactor=1.3, 
            minNeighbors=5, 
            minSize=(80, 80)
        )

        for (x, y, w, h) in faces:
            cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)

        # Show instantly
        cv2.imshow("IdeaPad Tracker - Zero Lag Mode", frame)
        cv2.waitKey(1) 

def main(args=None):
    rclpy.init(args=args)
    tracker = DirectFaceTracker()
    
    try:
        rclpy.spin(tracker)
    except KeyboardInterrupt:
        pass
    finally:
        # Clean up everything safely
        tracker.cap.release()
        cv2.destroyAllWindows()
        tracker.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
