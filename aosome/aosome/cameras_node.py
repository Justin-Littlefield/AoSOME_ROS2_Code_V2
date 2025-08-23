# Justin Littlefield
# AoSOME Cameras node python script

################################## PACKAGES ######################################
import rclpy
from rclpy.node import Node
from std_msgs.msg import UInt8
from std_msgs.msg import String
from std_msgs.msg import Float32MultiArray
from cv_bridge import CvBridge
import cv2
import cv2.aruco as aruco
import numpy as np
from sensor_msgs.msg import Image
import time
from datetime import datetime
import RPi.GPIO as GPIO


########################################## NODE ##########################################
class cameras(Node):


    ############################# INITILIZATION ###############################
    def __init__(self):
        super().__init__('Camera_Node')

        # creating the ros subscribers and publishers
        self.ros_setup_main()

        # setting up the cameras
        self.cameras_setup_main()

        # setting up the lights
        self.lights_setup()


    ############################ ROS PUBLISHERS, SUBSCRIBERS, AND TIMER SETUP ##########################
    def subscribers_setup(self):
        # level command topic
        video_command_topic = '/gui/command/video'

        # creating the video command subscriber
        self.video_command_sub = self.create_subscription(String, video_command_topic, self.video_command_callback, 10)
        self.video_command_sub


        self.get_logger().info("Video command subscriber created")

    def camera_frame_publisher_setup(self):

        # camera frame topics
        cam_1_frame_topic = '/sensors/cameras/level_1/frame'
        cam_2_frame_topic = '/sensors/cameras/level_2/frame'
        cam_3_frame_topic = '/sensors/cameras/level_3/frame'

        # creating the camera frame publishers
        self.cam_1_frame_pub = self.create_publisher(Image, cam_1_frame_topic, 10)
        self.cam_2_frame_pub = self.create_publisher(Image, cam_2_frame_topic, 10)
        self.cam_3_frame_pub = self.create_publisher(Image, cam_3_frame_topic, 10)

        self.get_logger().info("Camera frame publishers created")

    def camera_aruco_publisher_setup(self):

        # camera aruco topics
        cam_1_aruco_topic = '/sensors/cameras/level_1/aruco'
        cam_2_aruco_topic = '/sensors/cameras/level_2/aruco'
        cam_3_aruco_topic = '/sensors/cameras/level_3/aruco'

        # creating the camera aruco publishers
        self.cam_1_aruco_pub = self.create_publisher(Float32MultiArray, cam_1_aruco_topic, 10)
        self.cam_2_aruco_pub = self.create_publisher(Float32MultiArray, cam_2_aruco_topic, 10)
        self.cam_3_aruco_pub = self.create_publisher(Float32MultiArray, cam_3_aruco_topic, 10)

        self.get_logger().info("Camera aruco publishers created")

    def publishers_setup(self):

        # setting up the frame camera publishing topics
        self.camera_frame_publisher_setup()

        # settsettinginh up the aruco camera publishing topics
        self.camera_aruco_publisher_setup()

    def live_feed_setup(self):

        # how often the timer will be called 
        live_feed_update_time = 0.05 # seconds

        # creating the timer
        self.live_feed_timer = self.create_timer(live_feed_update_time, self.live_feed_callback)

    def ros_setup_main(self):

        # setting up the subscribers
        self.subscribers_setup()

        # setting up the publishers
        self.publishers_setup()

        # setting up the live feed timer
        self.live_feed_setup()


    ############################### LIGHTS SETUP ######################################
    def lights_setup(self):

        #pins for the lights
        light_1 = 29
        light_2 = 31
        light_3 = 33
        self.lights = [light_1, light_2, light_3]

        # setting up the board and the pins as outputs
        GPIO.setmode(GPIO.BOARD)
        GPIO.setwarnings(False)
        GPIO.setup(self.lights, GPIO.OUT)

        # turning them all off initially
        GPIO.output(self.lights[0], GPIO.LOW)
        GPIO.output(self.lights[1], GPIO.LOW)
        GPIO.output(self.lights[2], GPIO.LOW)

    ################################## CAMERAS SETUP ###################################
    def cameras_id_setup(self):

        # camera ids
        self.cam_1_id = "/dev/v4l/by-id/usb-Suyin_HD_Camera_200910120001-video-index0"

        # making sure that that camera 1 is found and opened 
        try:
            self.cam_1 = cv2.VideoCapture(self.cam_1_id)
            self.get_logger().info("Camera 1 recognized")
            self.cam_1_open = self.cam_1.isOpened()
            if self.cam_1_open:
                self.get_logger().info("Camera 1 open")
            else:
                self.get_logger().debug("Camera 1 not open")
        except ConnectionError:
            self.get_logger().debug("Camera 1 not recognized")

    def cameras_aruco_setup(self):

        # Setting up the aruco dictionary
        self.aruco_dict = aruco.getPredefinedDictionary(aruco.DICT_6X6_250)
        self.aruco_param = aruco.DetectorParameters()
        self.aruco_detector = aruco.ArucoDetector(self.aruco_dict, self.aruco_param)
        self.get_logger().info("Aruco setup complete")

    def cameras_bridge_setup(self):

        # creating cv2 bridge to allow ros to pass frames created by camera objects
        self.br = CvBridge()
        self.get_logger().info("OpenCV bridge created")

    def cameras_video_length_setup(self):

        # Setting the video length duration
        self.video_duration = 20 # seconds
        self.get_logger().info(f"Video length set to: {self.video_duration} seconds")

    def cameras_setup_main(self):

        # settinh up camera ids
        self.cameras_id_setup()

        # setting up camera aruco paramter ans dictionaries
        self.cameras_aruco_setup()

        # setting up ros and cv2 bridge
        self.cameras_bridge_setup()

        # setting up the video length
        self.cameras_video_length_setup()

        # putting the mode in idol for live stream first
        self.mode = "idol"
        self.get_logger().info("Mode in Idol")


    ##############################  LIVE FEED ###################################
    def live_feed_callback(self):

        # Allows the timer to stop sending things over the topic
        if self.mode == "idol":

            # Getting the frames of the cameras
            try:
                # capturing the frame of the camera
                ret_cam_1, frame_cam_1 = self.cam_1.read()
                # reframing to get samller picture for easier transmit and packing in gui
                frame_cam_1 = cv2.resize(frame_cam_1, (300, 200))

                # Only publishes image and aruco if the camera reading happens
                if ret_cam_1:
                    # converts the image to gray to help the aruco detector
                    gray_frame_cam_1 = cv2.cvtColor(frame_cam_1, cv2.COLOR_BGR2GRAY)
                    # Gets the corners and ids of the aruco figures
                    corners_cam_1, self.ids_cam_1, rejected_cam_1 = self.aruco_detector.detectMarkers(gray_frame_cam_1)
                    
                    # Determines if there is an aruco id on the screen
                    if self.ids_cam_1 is not None:
                        # Draws the corners around the aruco if there is one on the frame
                        cv2.aruco.drawDetectedMarkers(frame_cam_1, corners_cam_1, self.ids_cam_1)
                        # publishing the corners to the motor node
                        corners_cam_1 = corners_cam_1[0]
                        self.aruco_corners_publish(corners_cam_1, 1)
                        # gets the id of the aruco marker
                        self.cam_1_sample_id = self.ids_cam_1[0][0]

                    # publishes the image over the ros topic
                    self.cam_1_frame_pub.publish(self.br.cv2_to_imgmsg(frame_cam_1))
    
            except ConnectionError:
                self.get_logger().debug("Camera 1 Connection Error")

            # Can copy and paste this for the other cameras (from the try on)

    def aruco_corners_publish(self, corners, level):

        # declaring the message type
        corners_msg = Float32MultiArray()
        # changing corners variable into ros2 message format
        corners_np = np.array(corners)

        # updating the data of the ros2 message ith the variable
        corners_msg.data = corners_np.flatten().tolist()

        # publishing the message dependent on the camera detected it
        if level == 1:
            self.cam_1_aruco_pub.publish(corners_msg)
        elif level == 2:
            self.cam_2_aruco_pub.publish(corners_msg)
        elif level == 3:
            self.cam_3_aruco_pub.publish(corners_msg)


    ############################## VIDEO COMMAND CALLBACK ###################################
    # ROS SUBSCRIBER
    def video_command_callback(self, msg):

        self.mode = str(msg.data)
        # idol taken care of the timer because it goes to itsdelf every live_feed_time, 
        # this only needs to handle the capture command
        if self.mode == "video_1":
            # creating video object
            self.cam_1.release()
            try:
                video_cam = cv2.VideoCapture(self.cam_1_id)
                video_success_1 = True
            except ConnectionError:
                self.get_logger().debug("Video object level 1 unsuccessfull connection")
                video_success_1 = False
            try:
                # getting the sample id
                sample_id = self.cam_1_sample_id
                # getting the correct folder to save to
                level_folder = "Level_1"
                # making the process onyl occur if these happen
                sample_success_1 = True
            except AttributeError:
                self.get_logger().debug("Not find sample id")
                sample_success_1 = False

            # only if both things happen does it go onto next stage and turn on the light
            if sample_success_1 and video_success_1 == True:
                # turning on the light
                GPIO.output(self.lights[0], GPIO.HIGH)
                # Telling user that the video recording has started
                self.get_logger().info("Level 1 Recording Started")
                # going to main recording function
                self.video_main(video_cam, sample_id, level_folder)
            else:
                self.get_logger().info("Level 1 sample collection aborted")
                video_cam.release()
                self.cam_1 = cv2.VideoCapture(self.cam_1_id)
                self.mode == "idol"

            
        elif self.mode =="video_2":
            # creating video object
            self.cam_2.release()
            try:
                video_cam = cv2.VideoCapture(self.cam_2_id)
                video_success_2 = True
            except ConnectionError:
                self.get_logger().debug("Video object level 2 unsuccessfull connection")
                video_success_2 = False
            try:
                # getting the sample id
                sample_id = self.cam_2_sample_id
                # getting the correct folder to save to
                level_folder = "Level_2"
                # making the process onyl occur if these happen
                sample_success_2 = True
            except AttributeError:
                self.get_logger().debug("Not find sample id")
                sample_success_2 = False

            if sample_success_2 and video_success_2 == True:
                # turning on the light
                GPIO.output(self.lights[1], GPIO.HIGH)
                # Telling user that the video recording has started
                self.get_logger().info("Level 2 Recording Started")
                # going to main recording function
                self.video_main(video_cam, sample_id, level_folder)
            else:
                self.get_logger().info("Level 2 sample collection aborted")
                video_cam.release()
                self.cam_2 = cv2.VideoCapture(self.cam_2_id)
                self.mode == "idol"

        elif self.mode == "video_3":
            # creating video object
            self.cam_3.release()
            try:
                video_cam = cv2.VideoCapture(self.cam_3_id)
                video_success_3 = True
            except ConnectionError:
                self.get_logger().debug("Video object level 3 unsuccessfull connection")
                video_success_3 = False
            try:
                # getting the sample id
                sample_id = self.cam_3_sample_id
                # getting the correct folder to save to
                level_folder = "Level_3"
                # making the process onyl occur if these happen
                sample_success_3 = True
            except AttributeError:
                self.get_logger().debug("Not find sample id")
                sample_success_3 = False

            if sample_success_3 and video_success_3 == True:
                # turning on the light
                GPIO.output(self.lights[2], GPIO.HIGH)
                # Telling user that the video recording has started
                self.get_logger().info("Level 3 Recording Started")
                # going to main recording function
                self.video_main(video_cam, sample_id, level_folder)
            else:
                self.get_logger().info("Level 3 sample collection aborted")
                video_cam.release()
                self.cam_3 = cv2.VideoCapture(self.cam_3_id)
                self.mode == "idol"

    # RECORDING FUNCTIONS
    def video_path_setup(self, sample_id, level_folder):

        # getting the current time of when the sample recording is initiated
        now = datetime.now()

        hour = str(now.hour)
        minute = str(now.minute)
        second = str(now.second)

        # constructing the record path of the file
        record_path = "aosome_videos/" + level_folder + "/sample_" + str(sample_id) + "_H" + hour + "M" + minute + "S" + second + ".mp4"

        # returning the record path for the other functions to continue
        return record_path

    def video_record(self, file_path, video_camera):

        # getting the properties of the camera
        frame_width = int(video_camera.get(cv2.CAP_PROP_FRAME_WIDTH))
        frame_height = int(video_camera.get(cv2.CAP_PROP_FRAME_HEIGHT))
        fps = int(video_camera.get(cv2.CAP_PROP_FPS))
        
        # creating the writer obejct to save the video file
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        video_writer = cv2.VideoWriter(file_path, fourcc, fps, (frame_width, frame_height))

        # initializing the start time
        start_time = time.time()

        # recording for the video duration varibale defined in: def cameras_video_length_setup(self)
        while (time.time() - start_time) < self.video_duration:
            # getting the current frame
            ret_video, frame_video = video_camera.read()
            # breaking the loop if the video capture fails
            if not ret_video:
                self.get_logger().debug("Failed to capture video frame")
                break
            # writing the frame to the file
            video_writer.write(frame_video)
            # sending the frame overto the gui
            self.video_live_feed(frame_video)
        
        return video_writer
    
    def video_live_feed(self, video_frame):

        # reszing the frame to send over to the gui to have live_feed still
        video_frame_livefeed = cv2.resize(video_frame, (300, 200))

        # publishes the image over the ros topic
        if self.mode == "video_1":
            self.cam_1_frame_pub.publish(self.br.cv2_to_imgmsg(video_frame_livefeed))
        elif self.mode == "video_2":
            self.cam_2_frame_pub.publish(self.br.cv2_to_imgmsg(video_frame_livefeed))
        elif self.mode == "video_3":
            self.cam_3_frame_pub.publish(self.br.cv2_to_imgmsg(video_frame_livefeed))

    def video_cleanup(self, video_object, writer_object):

        # telling user thatvideo recording done
        self.get_logger().info("Video recording done")

        # releasing therecording objects
        video_object.release()
        writer_object.release()

        if self.mode == "video_1":
            try:
                self.cam_1 = cv2.VideoCapture(self.cam_1_id)
            except ConnectionError:
                self.get_logger().debug("Camera 1 not recognized")
        elif self.mode =="video_2":
            try:
                self.cam_2 = cv2.VideoCapture(self.cam_2_id)
            except ConnectionError:
                self.get_logger().debug("Camera 2 not recognized")
        elif self.mode == "video_3":
            try:
                self.cam_3 = cv2.VideoCapture(self.cam_3_id)
            except ConnectionError:
                self.get_logger().debug("Camera 3 not recognized")

        # turning off the lights
        GPIO.output(self.lights[0], GPIO.LOW)
        GPIO.output(self.lights[1], GPIO.LOW)
        GPIO.output(self.lights[2], GPIO.LOW)

        # going back to livefeed
        self.mode = "idol"

    def video_main(self, video_object, current_sample, current_level):

        # Setting up the file path
        path_to_recording = self.video_path_setup(current_sample, current_level)

        # starting the recording and sending live feed
        writer_object = self.video_record(path_to_recording, video_object)

        # getting cameras ready for idol mode 
        self.video_cleanup(video_object, writer_object)


################################  RUN ROS NODE ###################################
def run_node(args=None):
    rclpy.init(args=args)
    cameras_node = cameras()
    rclpy.spin(cameras_node)

    cameras_node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    run_node()