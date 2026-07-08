import typer

from app.core.config import get_settings
from app.core.logging import configure_logging
from app.db.session import SessionLocal
from app.ingestion.loader import ingest_data

cli = typer.Typer(help="DC OpsInsight data tools.")


@cli.callback()
def main() -> None:
    """Manage DC OpsInsight datasets."""


@cli.command()
def ingest() -> None:
    configure_logging()
    settings = get_settings()
    with SessionLocal() as db:
        result = ingest_data(db, settings.data_dir)
    typer.echo(result)


if __name__ == "__main__":
    cli()
