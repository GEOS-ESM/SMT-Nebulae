import click

from .click_support import GroupedOption


def common_paths(function):
    """Options for GEOS filesystem paths."""
    group = "Experiment Setup"
    function = click.option(
        "--geos_dir",
        cls=GroupedOption,
        help_group=group,
        show_default=True,
        default="../model/install-release",
        help="GEOS installation root containing the bin directory (relative to current directory)",
    )(function)
    function = click.option(
        "--top_exp_dir",
        cls=GroupedOption,
        help_group=group,
        show_default=True,
        default="./experiments",
        help="Top level experiments directory (relative to current directory). A dynamically named directory for this experiment will be generated under this directory",
    )(function)
    function = click.option(
        "--restart_setup_scripts_dir",
        cls=GroupedOption,
        help_group=group,
        default=None,
        help="Optional path to the NONHPC TBC scripts directory; prompts when omitted",
    )(function)
    return function


def common_experiment_setup(function):
    """Options controlling experiment setup and execution."""
    function = click.option(
        "--link/--no_link",
        cls=GroupedOption,
        help_group="Experiment Setup",
        show_default=True,
        default=True,
        help="Create a link to the GEOS executable in the experiment directory.",
    )(function)
    function = click.option(
        "--execute_on",
        cls=GroupedOption,
        help_group="Experiment Setup",
        show_default=True,
        type=click.Choice(["compute", "local", "none"], case_sensitive=False),
        default="compute",
        help="Choose where to execute the model. 'compute' submits the job via sbatch, 'local' runs the model in the current terminal (ensure you are not on the head node before using this option), and 'none' sets up the experiment but does not execute",
    )(function)
    return common_paths(function)


def experiment_identity(function):
    """Options for GCM and EMIP experiment identification."""
    function = click.option(
        "--exp_name",
        cls=GroupedOption,
        help_group="Experiment Setup",
        default=None,
        help="Experiment ID and directory name; defaults to a generated name.",
    )(function)
    function = click.option(
        "--exp_description",
        cls=GroupedOption,
        help_group="Experiment Setup",
        default=None,
        help="One-line experiment description; defaults to the experiment name.",
    )(function)
    return function
