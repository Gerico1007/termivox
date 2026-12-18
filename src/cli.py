"""
Termivox CLI - Command Line Interface

Handles all CLI commands:
- termivox              → Run normally
- termivox init         → First-time setup wizard
- termivox --help       → Show help

♠️ Nyro: CLI orchestration - clean entry points
🎸 JamAI: User-friendly command flow
🌿 Aureon: Guiding users from installation to activation
"""

import sys


def show_welcome():
    """Show welcome banner."""
    print("=" * 60)
    print("🎤 Termivox - Voice Recognition Bridge")
    print("=" * 60)
    print()


def show_enhanced_help():
    """Show enhanced help with all available commands."""
    show_welcome()
    print("USAGE:")
    print("  termivox [OPTIONS] [COMMAND]")
    print()
    print("COMMANDS:")
    print("  init              First-time setup wizard")
    print("                    - Downloads voice models")
    print("                    - Creates the config file")
    print()
    print("OPTIONS:")
    print("  --lang LANG       Language code (en, fr)")
    print("  --config PATH     Path to config file (default: ~/.termivox/settings.json)")
    print("  --no-toggle       Disable toggle interfaces")
    print("  --help, -h        Show this help message")
    print("  --version, -v     Show version")
    print()
    print("EXAMPLES:")
    print("  termivox init              # First-time setup")
    print("  termivox                   # Run normally")
    print("  termivox --lang fr         # Use French")
    print()
    print("FILES:")
    print("  ~/.termivox/settings.json  Configuration")
    print("  ~/.termivox/models/        Voice models")
    print()
    print("DOCUMENTATION:")
    print("  https://github.com/Gerico1007/termivox#readme")
    print()


def main_cli():
    """
    Main CLI entry point.

    Handles command routing for:
    - init command
    - normal operation
    """
    # Check for init command first (before argparse)
    if len(sys.argv) > 1 and sys.argv[1] == 'init':
        from termivox.init_wizard import run_init_wizard
        sys.exit(run_init_wizard())

    # Check for --help or -h
    if len(sys.argv) > 1 and sys.argv[1] in ['--help', '-h', 'help']:
        show_enhanced_help()
        sys.exit(0)

    # Check for --version
    if len(sys.argv) > 1 and sys.argv[1] in ['--version', '-v', 'version']:
        print("Termivox version 0.1.3")
        sys.exit(0)

    # Normal operation - delegate to main.py
    from termivox.main import main
    main()


if __name__ == '__main__':
    main_cli()
