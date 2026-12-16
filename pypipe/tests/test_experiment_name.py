import unittest
from pathlib import Path
from unittest.mock import patch

from click.testing import CliRunner

import run_GEOS
from run_helpers.gcm_setup import prepare_gcm_setup


class ExperimentNameTests(unittest.TestCase):
    def test_custom_identity_and_defaults(self):
        for mode, mode_args in (
            ("GCM", ["--duration", "1"]),
            ("EMIP", ["--start_year", "2005", "--season", "DJF"]),
        ):
            for identity_args, expected_name, expected_description in (
                ([], f"{mode}_C0024_L072_NX2_NY6", f"{mode}_C0024_L072_NX2_NY6"),
                (["--exp_name", "my_experiment"], "my_experiment", "my_experiment"),
                (
                    ["--exp_description", "A separate description"],
                    f"{mode}_C0024_L072_NX2_NY6",
                    "A separate description",
                ),
                (
                    ["--exp_name", "custom", "--exp_description", "Custom description"],
                    "custom",
                    "Custom description",
                ),
            ):
                with self.subTest(mode=mode, identity_args=identity_args):
                    args = [
                        mode,
                        "--machine",
                        "NONHPC",
                        "--horz",
                        "24",
                        "--vert",
                        "72",
                        "--nx",
                        "2",
                        "--ny",
                        "6",
                        "--execute_on",
                        "none",
                        *mode_args,
                        *identity_args,
                    ]
                    runner_class = getattr(run_GEOS, f"{mode}Runner")
                    with patch.object(runner_class, "run", autospec=True) as run:
                        result = CliRunner().invoke(run_GEOS.run_GEOS, args)
                    self.assertEqual(
                        result.exit_code, 0, f"{result.output}\n{result.exception}"
                    )
                    run.assert_called_once()
                    runner = run.call_args.args[0]
                    responses = prepare_gcm_setup(runner)
                    self.assertEqual(Path(runner.exp_dir).name, expected_name)
                    self.assertEqual(responses["expid"], expected_name)
                    self.assertEqual(responses["description"], expected_description)

    def test_pymodules_label_experiment_directory(self):
        for mode, mode_args in (
            ("GCM", ["--duration", "1"]),
            ("EMIP", ["--start_year", "2005", "--season", "DJF"]),
        ):
            for modules, suffix in (
                (None, ""),
                ("uw", "_ORCH_DACE_CPU_KJI_pyUW"),
                ("shoc", "_ORCH_DACE_CPU_KJI_pySHOC"),
                ("shoc,uw", "_ORCH_DACE_CPU_KJI_pyUW_pySHOC"),
            ):
                with self.subTest(mode=mode, modules=modules):
                    args = [
                        mode,
                        "--machine",
                        "NONHPC",
                        "--horz",
                        "24",
                        "--vert",
                        "72",
                        "--nx",
                        "2",
                        "--ny",
                        "6",
                        "--execute_on",
                        "none",
                        *mode_args,
                    ]
                    if modules is not None:
                        args += ["--pymodules", modules]

                    runner_class = getattr(run_GEOS, f"{mode}Runner")
                    with patch.object(runner_class, "run", autospec=True) as run:
                        result = CliRunner().invoke(run_GEOS.run_GEOS, args)

                    self.assertEqual(
                        result.exit_code, 0, f"{result.output}\n{result.exception}"
                    )
                    run.assert_called_once()
                    runner = run.call_args.args[0]
                    self.assertEqual(
                        Path(runner.exp_dir).name,
                        f"{mode}_C0024_L072_NX2_NY6{suffix}",
                    )

    def test_resolution_padding_preserves_wider_values(self):
        for mode, mode_args in (
            ("GCM", ["--duration", "1"]),
            ("EMIP", ["--start_year", "2005", "--season", "DJF"]),
        ):
            for horz, vert, expected in (
                ("1", "2", "C0001_L002"),
                ("0123", "072", "C0123_L072"),
                ("12345", "1234", "C12345_L1234"),
            ):
                with self.subTest(mode=mode, horz=horz, vert=vert):
                    args = [
                        mode,
                        "--machine",
                        "NONHPC",
                        "--horz",
                        horz,
                        "--vert",
                        vert,
                        "--nx",
                        "2",
                        "--ny",
                        "6",
                        "--execute_on",
                        "none",
                        *mode_args,
                    ]
                    runner_class = getattr(run_GEOS, f"{mode}Runner")
                    with patch.object(runner_class, "run", autospec=True) as run:
                        result = CliRunner().invoke(run_GEOS.run_GEOS, args)

                    self.assertEqual(
                        result.exit_code, 0, f"{result.output}\n{result.exception}"
                    )
                    run.assert_called_once()
                    runner = run.call_args.args[0]
                    self.assertEqual(
                        Path(runner.exp_dir).name, f"{mode}_{expected}_NX2_NY6"
                    )
                    self.assertEqual(runner.args.horz, horz)
                    self.assertEqual(runner.args.vert, vert)
