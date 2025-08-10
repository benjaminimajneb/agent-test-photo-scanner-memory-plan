"""
CLI Module

Command Line Interface for the Photo Scanner application.
Provides user-friendly commands for scanning, comparing, and syncing images.
"""

import click
import sys
from pathlib import Path
from typing import Optional
import logging

from .scanner import ImageScanner
from .indexer import ImageIndex
from .persistence import IndexPersistence
from .comparator import IndexComparator
from .synchronizer import ImageSynchronizer

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


@click.group()
@click.version_option(version="0.1.0")
def cli():
    """Photo Scanner Memory Plan - Image directory scanning and synchronization tool."""
    pass


@cli.command()
@click.argument('source_path', type=click.Path(exists=True, file_okay=False, dir_okay=True))
@click.option('--name', '-n', required=True, help='Name for the source index')
@click.option('--recursive/--no-recursive', default=True, help='Scan subdirectories recursively')
def scan(source_path: str, name: str, recursive: bool):
    """Scan a directory for images and create an index."""
    # Implementation placeholder - will be filled during TDD
    pass


@cli.command()
@click.argument('source_index', type=str)
@click.argument('target_path', type=click.Path(exists=True, file_okay=False, dir_okay=True))
@click.option('--target-name', '-t', help='Name for target index (auto-generated if not provided)')
def compare(source_index: str, target_path: str, target_name: Optional[str]):
    """Compare source index with target directory."""
    # Implementation placeholder - will be filled during TDD
    pass


@cli.command()
@click.argument('source_index', type=str)
@click.argument('target_path', type=click.Path(exists=True, file_okay=False, dir_okay=True))
@click.option('--target-name', '-t', help='Name for target index')
@click.option('--dry-run', is_flag=True, help='Show what would be copied without actually copying')
@click.option('--preserve-structure/--no-preserve-structure', default=True, 
              help='Preserve source directory structure')
def sync(source_index: str, target_path: str, target_name: Optional[str], dry_run: bool, preserve_structure: bool):
    """Synchronize missing images from source to target."""
    # Implementation placeholder - will be filled during TDD
    pass


@cli.command()
def list_indexes():
    """List all saved indexes."""
    # Implementation placeholder - will be filled during TDD
    pass


@cli.command()
@click.argument('index_name', type=str)
def show_index(index_name: str):
    """Show details of a saved index."""
    # Implementation placeholder - will be filled during TDD
    pass


@cli.command()
@click.argument('index_name', type=str)
@click.confirmation_option(prompt='Are you sure you want to delete this index?')
def delete_index(index_name: str):
    """Delete a saved index."""
    # Implementation placeholder - will be filled during TDD
    pass


def main():
    """Main entry point for the CLI application."""
    try:
        cli()
    except Exception as e:
        logger.error(f"Application error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()