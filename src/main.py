"""
Termivox - Voice Recognition with Toggle Control

Main entry point with support for multiple toggle interfaces:
- Global hotkey (default: Ctrl+Alt+V)
- System tray icon
- Desktop widget
- Hardware button (future)

♠️ Nyro: Multi-interface orchestration - all paths lead to toggle
🎸 JamAI: Voice flows, interfaces control, all in harmony
🌿 Aureon: The complete bridge - from voice to action, with control
"""

import os
import sys
import argparse
import threading
import time
from dotenv import load_dotenv
from termivox import paths
from termivox.voice.recognizer import Recognizer
from termivox.bridge.xdotool_bridge import XdotoolBridge
from termivox.ui.toggle_controller import ToggleController
from termivox.ui.config_loader import ConfigLoader
from termivox.ui.hotkey_interface import HotkeyInterface
from termivox.ui.tray_interface import TrayInterface
from termivox.ui.widget_interface import WidgetInterface
from termivox.ui.hardware_interface import HardwareInterface
from termivox.ai.ai_service import create_ai_service


def voice_recognition_loop(recognizer, xdotool_bridge):
    """
    Voice recognition loop - runs in background thread.
    Processes voice commands and types them via xdotool.

    Args:
        recognizer: Recognizer instance
        xdotool_bridge: XdotoolBridge instance
    """
    try:
        for command in recognizer.listen():
            if command:
                print(f"Recognized: {command}")
                xdotool_bridge.type_text(command)
    except KeyboardInterrupt:
        pass
    except Exception as e:
        print(f"[Voice Loop] Error: {e}")


def main():
    parser = argparse.ArgumentParser(
        description="Termivox - Voice Recognition with Toggle Control"
    )
    parser.add_argument(
        '--lang',
        default=None,
        help='Language code for Vosk model (en or fr). Overrides config file.'
    )
    parser.add_argument(
        '--config',
        default=None,
        help='Path to configuration file (default: ~/.termivox/settings.json)'
    )
    parser.add_argument(
        '--no-toggle',
        action='store_true',
        help='Disable toggle interfaces (original behavior)'
    )
    args = parser.parse_args()
    if args.config and not os.path.isfile(args.config):
        parser.error(f"configuration file not found: {args.config}")

    # API keys and configuration both come from ~/.termivox
    paths.prepare_home()
    load_dotenv(paths.env_file())
    config = ConfigLoader.load(args.config)

    # Language priority: CLI arg > config file > default
    lang = args.lang or config['voice']['language']

    print("=" * 60)
    print("🎤 Termivox - Voice Recognition Bridge")
    print("=" * 60)
    print(f"Language: {lang}")
    print()

    # Initialize AI service if enabled
    ai_service = None
    if config.get('ai', {}).get('enabled', False):
        ai_config = config['ai']
        try:
            ai_service = create_ai_service(
                provider=ai_config['provider'],
                api_key=None,  # Will use environment variables
                model=ai_config.get('model')
            )

            if ai_service and ai_service.is_available():
                print(f"✓ AI Enhancement: {ai_config['provider'].upper()}")
                print(f"  - Mode: {ai_config['buffer_mode']}")
                print(f"  - Model: {ai_service.model}")
            else:
                print(f"✗ AI Enhancement: {ai_config['provider'].upper()} not available")
                print(f"  - Check API key environment variable")
                ai_service = None
        except Exception as e:
            print(f"✗ AI Enhancement failed: {e}")
            ai_service = None
        print()

    # Initialize core components
    recognizer = Recognizer(
        lang=lang,
        auto_space=config['voice']['auto_space'],
        ai_service=ai_service,
        ai_buffer_mode=config.get('ai', {}).get('buffer_mode', 'sentence'),
        ai_buffer_size=config.get('ai', {}).get('buffer_size', 50)
    )
    xdotool_bridge = XdotoolBridge()

    # Original mode (no toggle interfaces)
    if args.no_toggle:
        print("Running in original mode (no toggle control)")
        print("Press Ctrl+C to exit")
        print()
        try:
            for command in recognizer.listen():
                if command:
                    print(f"Recognized: {command}")
                    xdotool_bridge.type_text(command)
        except KeyboardInterrupt:
            print("\nShutting down...")
            recognizer.close()
            sys.exit(0)

    # Toggle mode (default)
    print("Initializing toggle interfaces...")

    # Create toggle controller
    controller = ToggleController(recognizer)

    # Start voice recognition in background thread
    voice_thread = threading.Thread(
        target=voice_recognition_loop,
        args=(recognizer, xdotool_bridge),
        daemon=True
    )
    voice_thread.start()
    print("✓ Voice recognition started")

    # Initialize enabled interfaces
    interfaces = []

    # Hotkey interface
    if config['interfaces']['hotkey']['enabled']:
        try:
            hotkey = HotkeyInterface(
                controller,
                key_combo=config['interfaces']['hotkey']['key']
            )
            hotkey.start()
            interfaces.append(('hotkey', hotkey))
            print(f"✓ Hotkey: {config['interfaces']['hotkey']['key']}")
        except Exception as e:
            print(f"✗ Hotkey failed: {e}")

    # System tray interface
    if config['interfaces']['tray']['enabled']:
        try:
            tray = TrayInterface(controller)
            # Start tray in background thread (it will run its own loop)
            tray_thread = threading.Thread(target=tray.start, daemon=True)
            tray_thread.start()
            interfaces.append(('tray', tray))
            print("✓ System tray icon")
        except Exception as e:
            print(f"✗ Tray icon failed: {e}")

    # Desktop widget interface
    if config['interfaces']['widget']['enabled']:
        try:
            widget_config = config['interfaces']['widget']
            widget = WidgetInterface(
                controller,
                position=(widget_config['position']['x'], widget_config['position']['y']),
                size=(widget_config['size']['width'], widget_config['size']['height']),
                always_on_top=widget_config['always_on_top']
            )
            # Start widget in background thread
            widget_thread = threading.Thread(target=widget.start, daemon=True)
            widget_thread.start()
            interfaces.append(('widget', widget))
            print("✓ Desktop widget")
        except Exception as e:
            print(f"✗ Widget failed: {e}")

    # Hardware interface (stub)
    if config['interfaces']['hardware']['enabled']:
        try:
            hardware = HardwareInterface(
                controller,
                device=config['interfaces']['hardware']['device'],
                device_type=config['interfaces']['hardware']['device_type']
            )
            hardware.start()
            interfaces.append(('hardware', hardware))
            print("✓ Hardware interface (stub)")
        except Exception as e:
            print(f"✗ Hardware interface failed: {e}")

    print()
    print("=" * 60)
    print("Termivox is running!")
    print("=" * 60)
    print("Toggle voice recognition ON/OFF using enabled interfaces.")
    print("Press Ctrl+C to exit.")
    print("=" * 60)
    print()

    # Keep main thread alive
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n\nShutting down...")

        # Cleanup
        for name, interface in interfaces:
            try:
                interface.stop()
            except Exception as e:
                print(f"Error stopping {name}: {e}")

        recognizer.close()
        controller.shutdown()

        print("Termivox stopped. Goodbye!")
        sys.exit(0)


if __name__ == "__main__":
    main()