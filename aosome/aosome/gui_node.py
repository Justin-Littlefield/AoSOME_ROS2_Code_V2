# Justin Littlefield
# AoSOME GUI node python script

################################## PACKAGES ######################################
import rclpy
from rclpy.node import Node
from std_msgs.msg import UInt8
from std_msgs.msg import String
from std_msgs.msg import Float32MultiArray
from cv_bridge import CvBridge
import cv2
from sensor_msgs.msg import Image
import customtkinter as ctk
from PIL import Image as pilImg, ImageTk


######################################### NODE #######################################
class gui_app(Node):


    ######################### Initilization ############################
    def __init__(self):
        super().__init__('Gui_Node')

        # Setting up the subscribers and publishers
        self.ros_setup()

        # Setting up the gui
        self.gui_setup()


    ######################### ROS SUBSCRIBER AND PUBLISHER SETUP ###############################
    def publishers_setup(self):

        # topics
        video_command_topic = '/gui/command/video'
        motor_command_topic = '/gui/command/motor'

        # setting up video command publisher
        self.video_command_publisher = self.create_publisher(String, video_command_topic, 10)

        # setting up motor command publisher
        self.motor_command_publisher = self.create_publisher(String, motor_command_topic, 10)

        self.get_logger().info("Video command and level oommand publishers created")

    def cameras_subscriber_setup(self):

        # topics
        cam_1_topic = '/sensors/cameras/level_1/frame'
        cam_2_topic = '/sensors/cameras/level_2/frame'
        cam_3_topic = '/sensors/cameras/level_3/frame'

        # creating subsciber to the cameras in camera node
        self.cam_1_sub = self.create_subscription(Image, cam_1_topic, 
                                                  self.camera_1_callback, 10)
        self.cam_1_sub

        self.cam_2_sub = self.create_subscription(Image, cam_2_topic, 
                                                  self.camera_2_callback, 10)
        self.cam_2_sub

        self.cam_3_sub = self.create_subscription(Image, cam_3_topic, 
                                                  self.camera_3_callback, 10)
        self.cam_3_sub

        # creating bridge to allow the ros2 messages to be converted to cv2 images
        self.br = CvBridge()

        self.get_logger().info("Camera subscibers created")
        
    def accelerometer_subscriber_setup(self):

        # topics
        accel_topic = 'sensors/accelerometer'

        # creating subscriber to the accelerometer node
        self.acc_values_sub = self.create_subscription(UInt8, accel_topic, 
                                                       self.accelerometer_value_callback, 10)
        self.acc_values_sub

        self.get_logger().info("Accelerometer subscriber created")

    def electrical_prop_subscribers_setup(self):

        # topics
        electrical_1_topic = 'sensors/electrical/level_1'
        electrical_2_topic = 'sensors/electrical/level_2'
        electrical_3_topic = 'sensors/electrical/level_3'

        # creating subscriber to the monitor node
        self.electrical_level_1_sub = self.create_subscription(Float32MultiArray, electrical_1_topic, 
                                                               self.monitor_values_level_1_callback, 10)
        self.electrical_level_1_sub

        self.electrical_level_2_sub = self.create_subscription(Float32MultiArray, electrical_2_topic, 
                                                               self.monitor_values_level_2_callback, 10)
        self.electrical_level_2_sub

        self.electrical_level_3_sub = self.create_subscription(Float32MultiArray, electrical_3_topic, 
                                                               self.monitor_values_level_3_callback, 10)
        self.electrical_level_3_sub

        self.get_logger().info("Electrical properties subscribers created")

    def gui_update_timer_setup(self):
        # creating timer updates the gui every 0.05 seconds
        self.create_timer(0.05, self.gui_update_callback)

    def ros_setup(self):

        # setting up publishers
        self.publishers_setup()

        # setting up camera topics and message types
        self.cameras_subscriber_setup()

        # setting up accelerimeter topic
        self.accelerometer_subscriber_setup()

        # setting up electrical properties topics 
        self.electrical_prop_subscribers_setup()

        # setting up the gui update timer
        self.gui_update_timer_setup()


    ############################ GUI SETUP ###########################
    def gui_level_1_setup(self):
        # Rows 0-2 for level 1 (text, electrical properties, commands and video)
        # Title
        level_1_title = ctk.CTkLabel(self.gui, text="Level 1", 
                                     font=("Times New Roman", 20, "bold"))
        level_1_title.grid(row=0, column=2, pady=10, padx=10)

        # Electrical 
        self.level_1_elec = ctk.CTkLabel(self.gui, text="Electrical Properties: ", 
                                         font=("Times New Roman", 18, "bold"))
        self.level_1_elec.grid(row=1, column=0, pady=10, padx=10)

        # Video
        self.level_1_live_feed_ctk_image = ctk.CTkImage(light_image=pilImg.new("RGB", (640, 480), "black"), 
                                                        size=(300, 200))
        self.level_1_live_feed = ctk.CTkLabel(self.gui, text="", image=self.level_1_live_feed_ctk_image)
        self.level_1_live_feed.grid(row=2, column=0, pady=10, padx=10)

        level_1_video_button = ctk.CTkButton(self.gui, text="Video", width=125, height=25, 
                                             text_color="white", fg_color="gray", 
                                             hover_color="green", command=self.level_1_video_command, 
                                             font=("Times New Roman", 15))
        level_1_video_button.grid(row=2, column=1, pady=10, padx=10)

        # Motor commands
        level_1_motor_CCW_button = ctk.CTkButton(self.gui, text="Counter Clock-Wise", width=250, height=25,
                                                text_color="white", fg_color="gray", hover_color="blue", 
                                                command=self.level_1_motor_CCW)
        level_1_motor_CCW_button.grid(row=2, column=2, pady=10, padx=10)

        level_1_motor_CW_button = ctk.CTkButton(self.gui, text="Clock-Wise", width=250, height=25,
                                                text_color="white", fg_color="gray", hover_color="blue",
                                                command=self.level_1_motor_CW, font=("Times New Roman", 15))
        level_1_motor_CW_button.grid(row=2, column=3, pady=10, padx=10)

    def gui_level_2_setup(self):
        # Rows 3-5 for level 2 (text, electrical properties, commands and video)
        # Title
        level_2_title = ctk.CTkLabel(self.gui, text="Level 2", 
                                     font=("Times New Roman", 20, "bold"))
        level_2_title.grid(row=3, column=2, pady=10, padx=10)

        # Electrical
        self.level_2_elec = ctk.CTkLabel(self.gui, text="Electrical Properties: ", 
                                         font=("Times New Roman", 18, "bold"))
        self.level_2_elec.grid(row=4, column=0, pady=10, padx=10)

        # Video 
        self.level_2_live_feed_ctk_image = ctk.CTkImage(light_image=pilImg.new("RGB", (640, 480), "black"), 
                                                        size=(300, 200))
        self.level_2_live_feed = ctk.CTkLabel(self.gui, text="", image=self.level_2_live_feed_ctk_image)

        self.level_2_live_feed.grid(row=5, column=0, pady=10, padx=10)
        level_2_video_button = ctk.CTkButton(self.gui, text="Video", width=125, height=25, 
                                             text_color="white", fg_color="gray", 
                                             hover_color="green", 
                                             command=self.level_2_video_command, 
                                             font=("Times New Roman", 15))
        level_2_video_button.grid(row=5, column=1, pady=10, padx=10)

        # Motor commands
        level_2_motor_CCW_button = ctk.CTkButton(self.gui, text="Counter Clock-Wise", width=250, height=25,
                                                text_color="white", fg_color="gray", hover_color="blue", 
                                                command=self.level_2_motor_CCW, font=("Times New Roman", 15))
        level_2_motor_CCW_button.grid(row=5, column=2, pady=10, padx=10)

        level_2_motor_CW_button = ctk.CTkButton(self.gui, text="Clock-Wise", width=250, height=25,
                                                text_color="white", fg_color="gray", hover_color="blue",
                                                command=self.level_2_motor_CW, font=("Times New Roman", 15))
        level_2_motor_CW_button.grid(row=5, column=3, pady=10, padx=10)

    def gui_level_3_setup(self):
        # Rows 6-8 for level 3 (text, electrical properties, commands and video)
        # Title
        level_3_title = ctk.CTkLabel(self.gui, text="Level 3", 
                                     font=("Times New Roman", 20, "bold"))
        level_3_title.grid(row=6, column=2, pady=10, padx=10)

        # Elctrical
        self.level_3_elec = ctk.CTkLabel(self.gui, text="Electrical Properties: ", 
                                         font=("Times New Roman", 18, "bold"))
        self.level_3_elec.grid(row=7, column=0, pady=10, padx=10)

        # Video comamnd
        self.level_3_live_feed_ctk_image = ctk.CTkImage(light_image=pilImg.new("RGB", (640, 480), "black"), 
                                                        size=(300, 200))
        self.level_3_live_feed = ctk.CTkLabel(self.gui, text="", image=self.level_3_live_feed_ctk_image)
        self.level_3_live_feed.grid(row=8, column=0, pady=10, padx=10)
        level_3_video_button = ctk.CTkButton(self.gui, text="Video", width=125, height=25, 
                                             text_color="white", fg_color="gray", 
                                             hover_color="green", 
                                             command=self.level_3_video_command, 
                                             font=("Times New Roman", 15))
        level_3_video_button.grid(row=8, column=1, pady=10, padx=10)

        # Motor commands
        level_3_motor_CCW_button = ctk.CTkButton(self.gui, text="Counter Clock-Wise", width=250, height=25,
                                                text_color="white", fg_color="gray", hover_color="blue", 
                                                command=self.level_3_motor_CCW, 
                                                font=("Times New Roman", 15))
        level_3_motor_CCW_button.grid(row=8, column=2, pady=10, padx=10)

        level_3_motor_CW_button = ctk.CTkButton(self.gui, text="Clock-Wise", width=250, height=25,
                                                text_color="white", fg_color="gray", hover_color="blue",
                                                command=self.level_3_motor_CW, 
                                                font=("Times New Roman", 15))
        level_3_motor_CW_button.grid(row=8, column=3, pady=10, padx=10)

    def gui_accel_setup(self):
        # Row 9 for accelerometer data
        accel_title = ctk.CTkLabel(self.gui, text="Accelerometer Data: ", 
                                   font=("Times New Roman", 18, "bold"))
        accel_title.grid(row=9, column=0, pady=10, padx=10)

    def gui_setup(self):

        # Setting up the guis apperance and window size
        ctk.set_appearance_mode("Dark")
        self.gui = ctk.CTk()
        self.gui.geometry("1000x1000")

        # setting the different devices setup
        self.gui_level_1_setup()
        self.gui_level_2_setup()
        self.gui_level_3_setup()
        self.gui_accel_setup()
 

    ############################# GUI CALLBACK ##################################
    def gui_update_callback(self):
        # updating the gui
        self.gui.update()


    ############################ CAMERAS CALLBACK ###############################
    def camera_1_callback(self, msg):

        # getting the ros message and converting back to cv2 form
        cam_1_frame = self.br.imgmsg_to_cv2(msg)

        # changing the color mode
        cam_1_frame_rgb = cv2.cvtColor(cam_1_frame, cv2.COLOR_BGR2RGB)

        # forming into array with pillow
        pil_1_frame = pilImg.fromarray(cam_1_frame_rgb)

        # placing  pil image into ctk image object
        self.level_1_live_feed_ctk_image.configure(light_image=pil_1_frame)

        # placing the ctk image within the level 1 label
        self.level_1_live_feed.configure(image=self.level_1_live_feed_ctk_image)

    def camera_2_callback(self, msg):

        # getting the ros message and converting back to cv2 form
        cam_2_frame = self.br.imgmsg_to_cv2(msg)

        # changing the color mode
        cam_2_frame_rgb = cv2.cvtColor(cam_2_frame, cv2.COLOR_BGR2RGB)

        # forming into array with pillow
        pil_2_frame = pilImg.formarray(cam_2_frame_rgb)

        # placing  pil image into ctk image object
        self.level_12live_feed_ctk_image.configure(light_image=pil_2_frame)

        # placing the ctk image within the level 1 label
        self.level_2_live_feed.configure(image=self.level_2_live_feed_ctk_image)

    def camera_3_callback(self, msg):

        # getting the ros message and converting back to cv2 form
        cam_3_frame = self.br.imgmsg_to_cv2(msg)

        # changing the color mode
        cam_3_frame_rgb = cv2.cvtColor(cam_3_frame, cv2.COLOR_BGR2RGB)

        # forming into array with pillow
        pil_3_frame = pilImg.formarray(cam_3_frame_rgb)

        # placing  pil image into ctk image object
        self.level_3_live_feed_ctk_image.configure(light_image=pil_3_frame)

        # placing the ctk image within the level 1 label
        self.level_3_live_feed.configure(image=self.level_3_live_feed_ctk_image)


    ########################### ACCELEROMETER CALLBACK ###########################
    def accelerometer_value_callback(self, msg):
        self.get_logger().info("Will do")

    
    ########################### ELECTRICAL PROPERTIES CALLBACK ###############################
    def monitor_values_level_1_callback(self, msg):
        self.get_logger().info("Will do")

    def monitor_values_level_2_callback(self, msg):
        self.get_logger().info("Will do")

    def monitor_values_level_3_callback(self, msg):
        self.get_logger().info("Will do")


    #################################### CAMERA COMMANDS ########################################
    def level_1_video_command(self):

        # publishing the video command
        command_msg = String()
        command = "video_1"
        command_msg.data = command
        self.video_command_publisher.publish(command_msg)

    def level_2_video_command(self):
        # publishing the level
        level_msg = UInt8()
        level = 2
        level_msg.data = level
        self.level_publisher.publish(level_msg)

        # publishing the video command
        command_msg = String()
        command = "video"
        command_msg.data = command
        self.video_command_publisher.publish(command_msg)

    def level_3_video_command(self):
        # publishing the level
        level_msg = UInt8()
        level = 3
        level_msg.data = level
        self.level_publisher.publish(level_msg)

        # publishing the video command
        command_msg = String()
        command = "video"
        command_msg.data = command
        self.video_command_publisher.publish(command_msg)


    ################################## MOTOR COMMANDS #################################
    # Level 1
    def level_1_motor_CCW(self):
        command_msg = String()
        command = "level_1_CCW"
        command_msg.data = command
        self.motor_command_publisher.publish(command_msg)
        
    def level_1_motor_CW(self):
        command_msg = String()
        command = "level_1_CW"
        command_msg.data = command
        self.motor_command_publisher.publish(command_msg)

    # Level 2
    def level_2_motor_CCW(self):
        command_msg = String()
        command = "level_2_CCW"
        command_msg.data = command
        self.motor_command_publisher.publish(command_msg)

    def level_2_motor_CW(self):
        command_msg = String()
        command = "level_2_CW"
        command_msg.data = command
        self.motor_command_publisher.publish(command_msg)

    # Level 3
    def level_3_motor_CCW(self):
        command_msg = String()
        command = "level_3_CCW"
        command_msg.data = command
        self.motor_command_publisher.publish(command_msg)

    def level_3_motor_CW(self):
        command_msg = String()
        command = "level_3_CW"
        command_msg.data = command
        self.motor_command_publisher.publish(command_msg)


################################# RUN ROS NODE #################################
def run_node(args=None):
    rclpy.init(args=args)
    gui_node = gui_app()
    rclpy.spin(gui_node)

    gui_node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    run_node()
