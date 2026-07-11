from pathlib import Path


from ballot.exporter import BallotExporter
from ballot.config import Config
from ballot.ui import BallotScanner, BallotViewer, show_dialog


_conf = Config()


scanner = BallotScanner()


def main() -> None:
    while True:
        code = show_dialog()
        if code is None:
            break
        ballot = scanner.run(code)

        viewer = BallotViewer(ballot)
        viewer.run()
        BallotExporter(viewer.ballot, Path(_conf.ballots_directory)).export()
        scanner.reset()
