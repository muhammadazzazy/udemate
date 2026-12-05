#!/usr/bin/env python

"""Autoenroll into free Udemy courses based on links posted on various intermediary websites."""

from argparse import ArgumentParser, Namespace
from logging import Logger

from cli.udemate import Udemate
from config.settings import GUISettings, HeadlessSettings, Settings
from utils.logger import setup_logging


def parse_arguments() -> Namespace:
    """Parse command-line arguments."""
    parser: ArgumentParser = ArgumentParser()
    parser.add_argument(
        "--mode", choices=["headless", "gui", "hybrid"], default="hybrid"
    )
    return parser.parse_args()


def main() -> None:
    """Configure and run the automation tool."""
    try:
        args: Namespace = parse_arguments()
        if args.mode == "headless":
            settings: HeadlessSettings = HeadlessSettings()
        elif args.mode == "gui":
            settings: GUISettings = GUISettings()
        else:
            settings: Settings = Settings()
        logger: Logger = setup_logging()
        udemate: Udemate = Udemate(settings=settings, logger=logger)
        udemate.run(args.mode)
    except KeyboardInterrupt:
        logger.info("Exiting...")


if __name__ == "__main__":
    main()
