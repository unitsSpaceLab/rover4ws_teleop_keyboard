"""
  @author Simone Cottiga
  @email simone.cottiga@phd.units.it
  @email smcotti@gmail.com

  @author Matteo Caruso
  @email matteo.caruso@phd.units.it
  @email matteo.caruso1993@gmail.com
"""

import rclpy
from rclpy.node import Node
from rcl_interfaces.msg import SetParametersResult
from geometry_msgs.msg import Twist
from pynput import keyboard

import rclpy.parameter


class TeleopKeyboard(Node):
    def __init__(self):
        super().__init__('teleop_keyboard')
        self.declare_parameters(
            namespace='',
            #namespace=self.get_namespace(),
            parameters=[
                ('delta_x_speed', 0.1),
                ('delta_y_speed', 0.1),
                ('delta_theta_speed', 0.1),
                ('max_lin_vel', 1.0e9),
                ('max_ang_vel', 1.0e9),
            ],
        )
        self.get_params()
        self.vel_publisher = self.create_publisher(Twist, 'cmd_vel', 1)
        self.current_msg = Twist()
        self.timer = self.create_timer(0.1, self.timer_callback)
        #Start keyboard listener
        self.listener = keyboard.Listener(on_press=self.on_press, on_release=self.on_release)
        self.listener.start()
        self.print_commands()
        self.add_on_set_parameters_callback(self.params_callback)

    def destroy_node(self):
        #self.get_logger().info('Shutting down ROS kinematic node')
        self.listener.stop()
        return super().destroy_node()

    def timer_callback(self):
        self.vel_publisher.publish(self.current_msg)

    def get_params(self):
        # Load Teleop ROS package parameters
        self.delta_x     = self.get_parameter("delta_x_speed").get_parameter_value().double_value
        self.delta_y     = self.get_parameter("delta_y_speed").get_parameter_value().double_value
        self.delta_theta = self.get_parameter("delta_theta_speed").get_parameter_value().double_value
        self.max_vel_lin = self.get_parameter("max_lin_vel").get_parameter_value().double_value
        self.max_vel_ang = self.get_parameter("max_ang_vel").get_parameter_value().double_value

    def clip(self,x,min_val,max_val):
        if x < min_val:
            x = min_val
        elif x > max_val:
            x = max_val

        return x

    def on_press(self,key):
        try:
            if key.char == 'w':
                self.current_msg.linear.x += self.delta_x
            elif key.char == 'x':
                self.current_msg.linear.x -= self.delta_x
            elif key.char == 'a':
                self.current_msg.linear.y += self.delta_y
            elif key.char == 'd':
                self.current_msg.linear.y -= self.delta_y
            elif key.char == 'q':
                self.current_msg.angular.z += self.delta_theta
            elif key.char == 'e':
                self.current_msg.angular.z -= self.delta_theta
            elif key.char == 's':
                self.current_msg = Twist()
            elif key.char == 't':
                self.current_msg.angular.z = 0.0
            elif key.char == 'r':
                self.current_msg.linear.x = 0.0
                self.current_msg.linear.y = 0.0

            #Clipping
            self.current_msg.linear.x = self.clip(self.current_msg.linear.x, -self.max_vel_lin, self.max_vel_lin)
            self.current_msg.linear.y = self.clip(self.current_msg.linear.y, -self.max_vel_lin, self.max_vel_lin)
            self.current_msg.angular.z = self.clip(self.current_msg.angular.z, -self.max_vel_ang, self.max_vel_ang)

        except:
            pass

    def on_release(self,key):
        try:
            if key.char in ['w','x','a','d','q','e','s','r','t']:
                msg_to_print = 'Current commanded velocity is: linear x: %f; \t linear y: %f; \t angular z: %f;' % (self.current_msg.linear.x, self.current_msg.linear.y, self.current_msg.angular.z)
                self.get_logger().info(msg_to_print)
        except:
            pass

    def print_commands(self):
        msg_to_print = 'Reading from keyboard:\n' \
                     + '------------------------------------------------\n' \
                     + ' linear X vel:\tW -> increase\tX -> decrease\n' \
                     + ' linear Y vel:\tA -> increase\tD -> decrease\n' \
                     + ' angular Z vel:\tQ -> increase\tE -> decrease\n' \
                     + ' S -> stop\tR -> keep rotation only\n'\
                     + '          \tT -> keep translation only\n' \
                     + '------------------------------------------------'
        self.get_logger().info(msg_to_print)

    def params_callback(self,params):
        for par in params:
            if par.name == "delta_x_speed":
                self.delta_x = par.get_parameter_value().double_value
            elif par.name == "delta_y_speed":
                self.delta_y = par.get_parameter_value().double_value
            elif par.name == "delta_theta_speed":
                self.delta_theta = par.get_parameter_value().double_value
            elif par.name == "max_lin_vel":
                self.max_vel_lin = par.get_parameter_value().double_value
            elif par.name == "max_ang_vel":
                self.max_vel_ang = par.get_parameter_value().double_value

        return SetParametersResult(successful=True)


def main():
    rclpy.init()
    teleop_node = TeleopKeyboard()
    try:
        rclpy.spin(teleop_node)
    except KeyboardInterrupt:
        pass
    teleop_node.destroy_node()
    rclpy.try_shutdown()


if __name__ == '__main__':
        main()
