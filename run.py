"""Start ParkPermit.

python run.py                 all defences ON
python run.py --weak roles    roles defence OFF (demo)
python run.py --weak csrf     CSRF defence OFF (demo)
python run.py --weak limit    rate limit OFF (demo)
"""
import argparse

from parkpermit import create_app

parser = argparse.ArgumentParser()
parser.add_argument("--weak", choices=["roles", "csrf", "limit"])
weak = parser.parse_args().weak
create_app(weak=weak).run(host="127.0.0.1", port=5000, debug=False)
