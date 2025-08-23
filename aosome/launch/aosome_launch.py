# Justin Littlefield
# AoSOME launch file python script


################################################# PACKAGES ################################
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare
import os
from ament_index_python import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription


###################### LAUNCH #####################
def generate_launch_description():
    return LaunchDescription([
        
        # camera node launches
        Node(
            package='aosome',
            executable = 'cameras',
            name='Camera_Node'
        ),

        # gui node launches
        Node(
            package='aosome',
            executable='gui',
            name='Gui_Node',
        ),

        # motor node launches
        Node(
            package='aosome',
            executable='motors',
            name='Motor_Node',
        ),

        # can repeat for other nodes you want

    ])