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
from rclpy.executors import ExternalShutdownException
from rclpy.exceptions import RCLError

from rcl_interfaces.msg import SetParametersResult
from geometry_msgs.msg import Twist
from pynput import keyboard


class TeleopKeyboard(Node):
    def __init__(self):
        super().__init__('teleop_keyboard')

        self.declare_parameters(
            namespace='',
            parameters=[
                ('delta_x_speed', 0.1),
                ('delta_y_speed', 0.1),
                ('delta_theta_speed', 0.1),
                ('max_lin_vel', 1.0e9),
                ('max_ang_vel', 1.0e9),
                ('print_commands', True),
            ],
        )

        self.get_params()

        self.vel_publisher = self.create_publisher(Twist, 'cmd_vel', 1)
        self.current_msg = Twist()
        self.timer = self.create_timer(0.1, self.timer_callback)

        # Start keyboard listener
        self.listener = keyboard.Listener(
            on_press=self.on_press,
            on_release=self.on_release
        )
        self.listener.start()

        self.print_commands()
        self.add_on_set_parameters_callback(self.params_callback)

    def destroy_node(self):
        self.listener.stop()
        self.listener.join()
        return super().destroy_node()

    def timer_callback(self):
        self.vel_publisher.publish(self.current_msg)

    def get_params(self):
        self.delta_x = self.get_parameter('delta_x_speed').value
        self.delta_y = self.get_parameter('delta_y_speed').value
        self.delta_theta = self.get_parameter('delta_theta_speed').value
        self.max_vel_lin = self.get_parameter('max_lin_vel').value
        self.max_vel_ang = self.get_parameter('max_ang_vel').value
        self.print_commands_enabled = self.get_parameter('print_commands').value

    def clip(self, x, min_val, max_val):
        return max(min_val, min(x, max_val))

    def on_press(self, key):
        char = getattr(key, 'char', None)

        if char is None:
            return

        if char == 'w':
            self.current_msg.linear.x += self.delta_x
        elif char == 'x':
            self.current_msg.linear.x -= self.delta_x
        elif char == 'a':
            self.current_msg.linear.y += self.delta_y
        elif char == 'd':
            self.current_msg.linear.y -= self.delta_y
        elif char == 'q':
            self.current_msg.angular.z += self.delta_theta
        elif char == 'e':
            self.current_msg.angular.z -= self.delta_theta
        elif char == 's':
            self.current_msg = Twist()
        elif char == 't':
            self.current_msg.angular.z = 0.0
        elif char == 'r':
            self.current_msg.linear.x = 0.0
            self.current_msg.linear.y = 0.0

        else:
            return

        # Clipping
        self.current_msg.linear.x = self.clip(
            self.current_msg.linear.x,
            -self.max_vel_lin,
            self.max_vel_lin
        )
        self.current_msg.linear.y = self.clip(
            self.current_msg.linear.y,
            -self.max_vel_lin,
            self.max_vel_lin
        )
        self.current_msg.angular.z = self.clip(
            self.current_msg.angular.z,
            -self.max_vel_ang,
            self.max_vel_ang
        )

    def on_release(self, key):
        char = getattr(key, 'char', None)

        if self.print_commands_enabled and char in ['w', 'x', 'a', 'd', 'q', 'e', 's', 'r', 't']:
            msg_to_print = (
                'Current commanded velocity is: '
                'linear x: %f; \t linear y: %f; \t angular z: %f;'
                % (
                    self.current_msg.linear.x,
                    self.current_msg.linear.y,
                    self.current_msg.angular.z
                )
            )
            self.get_logger().info(msg_to_print)

    def print_commands(self):
        msg_to_print = (
            'Reading from keyboard:\n'
            '------------------------------------------------\n'
            ' linear X vel:\tW -> increase\tX -> decrease\n'
            ' linear Y vel:\tA -> increase\tD -> decrease\n'
            ' angular Z vel:\tQ -> increase\tE -> decrease\n'
            ' S -> stop\tR -> keep rotation only\n'
            '          \tT -> keep translation only\n'
            '------------------------------------------------'
        )
        self.get_logger().info(msg_to_print)

    def params_callback(self, params):
        param_attributes = {
            'delta_x_speed': 'delta_x',
            'delta_y_speed': 'delta_y',
            'delta_theta_speed': 'delta_theta',
            'max_lin_vel': 'max_vel_lin',
            'max_ang_vel': 'max_vel_ang',
            'print_commands': 'print_commands_enabled',
        }

        for par in params:
            attr = param_attributes.get(par.name)

            if attr is None:
                continue

            new_value = par.value
            old_value = getattr(self, attr)

            if old_value != new_value:
                setattr(self, attr, new_value)
                self.get_logger().info(
                    f'Parameter {par.name} changed to {new_value}'
                )

        return SetParametersResult(successful=True)


def main(args=None):
    rclpy.init(args=args)
    teleop_node = TeleopKeyboard()

    try:
        rclpy.spin(teleop_node)

    except KeyboardInterrupt:
        pass

    except (ExternalShutdownException, RCLError, RuntimeError):
        # Suppress executor errors only when the ROS context
        # has already been shut down.
        if rclpy.ok():
            raise

    finally:
        try:
            teleop_node.destroy_node()
        finally:
            rclpy.try_shutdown()


if __name__ == '__main__':
    main()
