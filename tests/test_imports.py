def test_import_czy_package():
    import czy

    assert hasattr(czy, "__version__")


def test_cli_module_importable():
    # Typer may not be installed in the environment, but importing the CLI
    # module shouldn't raise an ImportError due to optional dependency handling.
    import importlib

    mod = importlib.import_module("czy.cli.main")
    assert hasattr(mod, "main")
