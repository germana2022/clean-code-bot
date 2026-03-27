"""CLI module for the Clean Code Bot.

This module provides the command-line interface using Click,
with options for input/output paths, LLM configuration, and verbose mode.
"""

import sys
import click
from pathlib import Path
from typing import Optional

from .config import ConfigManager, get_config_manager
from .refactor_service import RefactorService, create_refactor_service
from .output_writer import OutputWriter, create_output_writer


@click.command()
@click.argument(
    "input_file",
    type=click.Path(exists=True, path_type=Path),
    required=True
)
@click.option(
    "-o",
    "--output",
    "output_file",
    type=click.Path(path_type=Path),
    help="Output file path (default: <input>_refactored.<ext>)"
)
@click.option(
    "--output-dir",
    type=click.Path(path_type=Path),
    help="Output directory (default: same as input)"
)
@click.option(
    "--provider",
    "llm_provider",
    type=click.Choice(["openai", "groq"], case_sensitive=False),
    help="LLM provider (default: from config)"
)
@click.option(
    "-m",
    "--model",
    "model",
    help="Model name (default: from config)"
)
@click.option(
    "-t",
    "--temperature",
    type=float,
    help="Sampling temperature (default: 0.2)"
)
@click.option(
    "--no-report",
    is_flag=True,
    help="Skip generating change report"
)
@click.option(
    "-v",
    "--verbose",
    is_flag=True,
    help="Enable verbose output"
)
@click.option(
    "--language",
    type=click.Choice(["python", "javascript", "typescript"], case_sensitive=False),
    help="Programming language (auto-detected from extension if not specified)"
)
@click.option(
    "--env-file",
    type=click.Path(exists=True, path_type=Path),
    help="Path to .env file"
)
def main(
    input_file: Path,
    output_file: Optional[Path],
    output_dir: Optional[Path],
    llm_provider: Optional[str],
    model: Optional[str],
    temperature: Optional[float],
    no_report: bool,
    verbose: bool,
    language: Optional[str],
    env_file: Optional[Path]
) -> None:
    """Clean Code Bot - Automated Refactoring Tool

    Refactor poorly structured code into clean, documented, SOLID-compliant code.
    
    INPUT_FILE: Path to the file to refactor
    """
    try:
        if verbose:
            click.echo("Starting Clean Code Bot...")

        config = get_config_manager(env_file)
        app_config = config.get_app_config()

        if verbose:
            click.echo(f"LLM Provider: {app_config.llm.provider}")
            click.echo(f"Model: {app_config.llm.model}")

        if llm_provider:
            app_config.llm.provider = llm_provider
        if model:
            app_config.llm.model = model
        if temperature is not None:
            app_config.llm.temperature = temperature

        refactor_service = create_refactor_service(config)

        if verbose:
            click.echo(f"Input file: {input_file}")

        result = refactor_service.refactor_file(
            input_path=str(input_file),
            output_path=str(output_file) if output_file else None,
            generate_report=not no_report,
            language=language
        )

        if not result.success:
            click.echo("Error(s) during refactoring:", err=True)
            for error in result.errors:
                click.echo(f"  - {error}", err=True)
            sys.exit(1)

        if result.warnings and verbose:
            click.echo("\nWarnings:")
            for warning in result.warnings:
                click.echo(f"  - {warning}")

        output_path = input_file.parent / f"{input_file.stem}_refactored{input_file.suffix}"
        if output_file:
            output_path = output_file

        click.echo(f"\nRefactored code saved to: {output_path}")

        if result.report and not no_report:
            report_path = input_file.parent / f"{input_file.stem}_report.md"
            if output_dir:
                report_path = output_dir / f"{input_file.stem}_report.md"

            output_writer = create_output_writer()
            output_writer.write_report(report_path, result.report)
            click.echo(f"Change report saved to: {report_path}")

        if verbose:
            original_lines = len(result.original_content.splitlines())
            refactored_lines = len(result.refactored_content.splitlines())
            click.echo(f"\nStatistics:")
            click.echo(f"  Original lines: {original_lines}")
            click.echo(f"  Refactored lines: {refactored_lines}")

        click.echo("\nRefactoring completed successfully!")

    except ValueError as e:
        click.echo(f"Configuration error: {e}", err=True)
        if verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)
    except Exception as e:
        click.echo(f"Error: {e}", err=True)
        if verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
