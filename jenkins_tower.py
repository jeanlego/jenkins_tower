from m4t_tower_light import M4TTowerLight
import jenkins
import argparse
import sys
import time
import netrc
import logging
logger = logging.getLogger(__name__)

logging.getLogger("urllib3").setLevel(logging.WARNING)

class StatusLight():
    _map = {
        "SUCCESS": "green",
        "FAILURE": "red",
        "UNSTABLE": "yellow",
    }
    def __init__(self):
        self._tower = M4TTowerLight()

    def set(self, status: str):
        if status not in self._map:
            status = "UNSTABLE"
            logger.warning(f"Unknown status {status}, defaulting to UNSTABLE")
        self._tower.set(self._map[status], "off", "off")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verbose", "-v", help="Enable verbose output", action="store_true", default=False)
    parser.add_argument("--username", "-u", help="The jenkins username", default=None)
    parser.add_argument("--password", "-p", help="The jenkins password", default=None)
    parser.add_argument("--period", "-P", help="The polling period in seconds", default=30, type=int)
    parser.add_argument("url", help="The jenkins server url")
    parser.add_argument("jobname", help="The jenkins job name to monitor")
    args = parser.parse_args()

    loglevel = "DEBUG" if args.verbose else "WARNING"
    logging.basicConfig(level=getattr(logging, loglevel.upper(), None))

    if args.username is None or args.password is None:
        try:
            auth = netrc.netrc().authenticators(args.url.replace("http://", "").replace("https://", ""))
            if auth:
                args.username, _, args.password = auth
        except FileNotFoundError:
            logger.warning("No .netrc file found, proceeding without authentication")

    light = StatusLight()
    logger.info("Starting monitoring loop")
    server = jenkins.Jenkins(args.url, username=args.username, password=args.password)

    last_build_number = -1
    build = None
    while True:
        buildid = server.get_job_info(args.jobname)['lastCompletedBuild']['number']
        logger.info(f"Latest completed build: {buildid}")            
        build = server.get_build_info(args.jobname, buildid)
        light.set(build['result'])
        time.sleep(args.period)




if __name__ == "__main__":
    sys.exit(main())
