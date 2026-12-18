#!/bin/bash
# Run Termivox from a source checkout.
# Uses the termivox-env virtual environment when it exists. Arguments are passed
# on to the termivox command: ./run.sh --lang fr

cd "$(dirname "$0")" || exit 1

if [ -f termivox-env/bin/activate ]; then
    source termivox-env/bin/activate
fi

if ! command -v termivox > /dev/null; then
    echo "The termivox command is not installed. From this directory, run:"
    echo "  python3 -m venv termivox-env"
    echo "  source termivox-env/bin/activate"
    echo "  pip install -e ."
    echo "  termivox init"
    exit 1
fi

exec termivox "$@"
