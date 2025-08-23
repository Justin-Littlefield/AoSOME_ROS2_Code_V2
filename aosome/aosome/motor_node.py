# Justin Littlefield
# AoSOME Motor node python script

################################### PACKAGES ################################
import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from std_msgs.msg import Float32MultiArray
import numpy as np
import time
import RPi.GPIO as GPIO


######################################## NODE ############################################
class motors(Node):


    ############################### INITILIZATION ##############################
    def __init__(self):
        super().__init__("Motor_Node")

        # setting up ros2 
        self.ros_setup_main()

        # setting up the motors
        self.motor_setup_main()


    ################################# ROS SETUP ###############################
    def ros_aruco_subscriber_setup(self):

        # topics
        cam_1_aruco_topic = '/sensors/cameras/level_1/aruco'
        cam_2_aruco_topic = '/sensors/cameras/level_2/aruco'
        cam_3_aruco_topic = '/sensors/cameras/level_3/aruco'

        # creating aruco corner subscribers
        self.aruco_level_1_sub = self.create_subscription(Float32MultiArray, cam_1_aruco_topic, self.motor_1_closed_control_callback, 10)
        self.aruco_level_1_sub

        self.aruco_level_2_sub = self.create_subscription(Float32MultiArray, cam_2_aruco_topic, self.motor_2_closed_control_callback, 10)
        self.aruco_level_2_sub

        self.aruco_level_3_sub = self.create_subscription(Float32MultiArray, cam_3_aruco_topic, self.motor_3_closed_control_callback, 10)
        self.aruco_level_3_sub

        self.get_logger().info("Motor aruco, closed loop subscribers created")

    def ros_motor_command_subscriber_setup(self):

        #topic
        motor_command_topic = '/gui/command/motor'

        # creating motor command subscriber
        self.motor_command_sub = self.create_subscription(String, motor_command_topic, self.motor_command_callback, 10)
        self.motor_command_sub

        self.get_logger().info("Motor command subscrtiber created")

    def ros_setup_main(self):
        
        # setting up aruco subscribers
        self.ros_aruco_subscriber_setup()
        
        # setting up motor command subscriber
        self.ros_motor_command_subscriber_setup()
        

    ############################### MOTOR SETUP ################################
    def motor_closed_control_setup(self):
        # stops the motor closed loop lasting for more than 5 seconds
        self.timeout = 5 #seconds
        # pizel error toelrable for the sample to be alligned
        self.tolerable_error = 20 #pixels

        # alligned positions for the different levels
        self.alligned_BR_pos_l1 = 100
        self.alligned_BR_pos_l2 = 100
        self.alligned_BR_pos_l3 = 100

        self.close_control_1 = False
        self.close_control_2 = False
        self.close_control_3 = False

    def motor_pin_setup(self):
        # MOTOR PINS
        # level 1
        self.motor_1_dir = 13
        self.motor_1_pull = 23
        # level 2
        self.motor_2_dir = 12
        self.motor_2_pull = 21
        # level 3
        self.motor_3_dir = 11
        self.add_on_set_parameters_callbackmotor_3_pull = 22

        self.motor_pins = [self.motor_1_dir, self.motor_1_pull, self.motor_2_dir, self.motor_2_pull, self.motor_3_dir, self.motor_3_pull]

        # setting up the board and the pins as outputs
        GPIO.setmode(GPIO.BOARD)
        GPIO.setwarnings(False)
        GPIO.setup(self.motor_pins, GPIO.OUT)

    def motor_setup_main(self):

        # setting up the gpio pins and the gpio board
        self.motor_pin_setup()

        # setting up the closed loop control scheme
        self.motor_closed_control_setup()

        # setting up the time between each pulse of the motor
        self.step_time_delay = 0.05 # seconds

        self.get_logger().info("Motor GPIO setup complete")

        
    ############################## MOTOR CLOSED LOOP CALLBACK ##############################
    # Dont want a while loop because then the callback doesnt get called again, 
    # instead rely on the fact that the camera will publish the aruco data every 0.05 seconds
    def motor_1_closed_control_callback(self, msg):
        if self.close_control_1:
            aruco_corners_l1 = np.array(msg.data)

            # making sure that the movement stops after timeout or the pixel error is small enough
            if (time.time() - self.start_time_1) > self.timeout:
                self.get_logger().info("Level 1 Allignment Fail")
                self.close_contrl_1 = False
            if abs(aruco_corners_l1 - self.alligned_BR_pos_l1) < self.tolerable_error:
                self.get_logger().info("Level 1 Allignment Successfull")
                self.close_contrl_1 = False

            # changes the direction the motor will turn depending on the sign of the difference
            if (aruco_corners_l1 - self.alligned_BR_pos_l1) < 0:
                GPIO.output(self.motor_1_dir, GPIO.LOW)
            else:
                GPIO.output(self.motor_1_dir, GPIO.HIGH)

            # moves the motor by 1 degree
            self.motor_move(self.motor_1_pull, 5)

    def motor_2_closed_control_callback(self, msg):
        if self.close_control_2:
            aruco_corners_l2 = np.array(msg.data)

            # making sure that the movement stops after timeout or the pixel error is small enough
            if (time.time() - self.start_time_2) > self.timeout:
                self.get_logger().info("Level 2 Allignment Fail")
                self.close_contrl_2 = False
            if abs(aruco_BR_corner_pos_l2 - self.alligned_BR_pos_l2) < self.tolerable_error:
                self.get_logger().info("Level 2 Allignment Successfull")
                self.close_contrl_2 = False

            # changes the direction the motor will turn depending on the sign of the difference
            if (aruco_BR_corner_pos_l2 - self.alligned_BR_pos_l2) < 0:
                GPIO.output(self.motor_2_dir, GPIO.LOW)
            else:
                GPIO.output(self.motor_2_dir, GPIO.HIGH)

            # moves the motor by 1 degree
            self.motor_move(self.motor_2_pull, 5)

    def motor_3_closed_control_callback(self, msg):
        if self.close_control_3:
            aruco_corners_l3 = np.array(msg.data)

            # making sure that the movement stops after timeout or the pixel error is small enough
            if (time.time() - self.start_time_3) > self.timeout:
                self.get_logger().info("Level 3 Allignment Fail")
                self.close_contrl_3 = False
            if abs(aruco_BR_corner_pos_l3 - self.alligned_BR_pos_l3) < self.tolerable_error:
                self.get_logger().info("Level 3 Allignment Successfull")
                self.close_contrl_3 = False

            # changes the direction the motor will turn depending on the sign of the difference
            if (aruco_BR_corner_pos_l3 - self.alligned_BR_pos_l3) < 0:
                GPIO.output(self.motor_3_dir, GPIO.LOW)
            else:
                GPIO.output(self.motor_3_dir, GPIO.HIGH)

            # moves the motor by 1 degree
            self.motor_move(self.motor_3_pull, 5)


    ############################## MOTOR CALLBACK ############################
    def motor_move(self, motor_pull_pin, degrees):

        # moving the stepper motor by certain amount of degrees
        for i in range(degrees):
            GPIO.output(motor_pull_pin, GPIO.HIGH)
            time.sleep(self.step_time_delay)
            GPIO.output(motor_pull_pin, GPIO.LOW)
            time.sleep(self.step_time_delay)

    def motor_open_control(self, motor_pull_pin, motor_command):

        # 15 degrees makes the number of iterations n = 71
        n = 71
        self.motor_gpio_move(motor_pull_pin, n)

        if motor_command == "level_1_CCW" or motor_command == "level_1_CW":
            self.close_control_1 = True
            self.start_time_1 = time.time()
            self.get_logger().info("Level 1 Sample Allign Begin")
        elif motor_command == "level_2_CCW" or motor_command == "level_2_CW":
            self.close_control_2 = True
            self.start_time_2 = time.time()
            self.get_logger().info("Level 2 Sample Allign Begin")
        elif motor_command == "level_3_CCW" or motor_command == "level_3_CW":
            self.close_control_3 = True
            self.start_time_3 = time.time()
            self.get_logger().info("Level 3 Sample Allign Begin")

    def motor_direction_and_level(self, motor_command):
        if motor_command == "level_1_CCW":
            GPIO.output(self.motor_1_dir, GPIO.HIGH)
            motor_pull_pin = self.motor_1_pull

        if motor_command == "level_1_CW":
            GPIO.output(self.motor_1_dir, GPIO.LOW)
            motor_pull_pin = self.motor_1_pull

        if motor_command == "level_2_CCW":
            GPIO.output(self.motor_2_dir, GPIO.HIGH)
            motor_pull_pin = self.motor_2_pull

        if motor_command == "level_2_CW":
            GPIO.output(self.motor_2_dir, GPIO.LOW)
            motor_pull_pin = self.motor_2_pull

        if motor_command == "level_3_CCW":
            GPIO.output(self.motor_3_dir, GPIO.HIGH)
            motor_pull_pin = self.motor_3_pull

        if motor_command == "level_3_CW":
            GPIO.output(self.motor_3_dir, GPIO.LOW)
            motor_pull_pin = self.motor_3_pull

        return motor_pull_pin

    def motor_main(self, control):

        pull_pin = self.motor_direction_and_level(control)

        # moving a set number of degrees
        self.motor_open_control(pull_pin, control)

    def motor_command_callback(self, msg):
        motor_control = str(msg.data)

        self.motor_main(motor_control)

################################# RUN ROS NODE #################################
def run_node(args=None):
    rclpy.init(args=args)
    motor_node = motors()
    rclpy.spin(motor_node)

    motor_node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    run_node()

