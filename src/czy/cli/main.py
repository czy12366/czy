from typing import Optional


def main() -> None:
    try:
        import typer
    except Exception:  # pragma: no cover - optional dependency
        # Provide a minimal fallback to avoid import failure when typer isn't installed.
        print("Typer is not installed. Install 'typer' to use the CLI.")
        return

    app = typer.Typer(help="CZY CLI - Mark Six research framework")

    @app.command()
    def hello(name: Optional[str] = typer.Argument(None, help="Name to greet")) -> None:
        """Simple greeting command."""
        if name:
            typer.echo(f"Hello, {name}!")
        else:
            typer.echo("Hello from CZY!")

    @app.command()
    def version() -> None:
        from czy import __version__

        typer.echo(__version__)

    app()


if __name__ == "__main__":
    main()
