import unittest
import os
import argparse
from unittest import mock

from ai_diplomacy.game_config import GameConfig

class TestGameConfigWithToml(unittest.TestCase):
    def setUp(self):
        """Create a dummy TOML file path for each test."""
        self.dummy_toml_path = "temp_test_config.toml"

    def tearDown(self):
        """Remove the dummy TOML file after each test."""
        if os.path.exists(self.dummy_toml_path):
            os.remove(self.dummy_toml_path)

    def create_game_config(self, toml_content: str, cli_args: dict = None) -> GameConfig:
        """Helper to write TOML content and instantiate GameConfig."""
        with open(self.dummy_toml_path, "w") as f:
            f.write(toml_content)
        
        args_dict = {"game_config_file": self.dummy_toml_path}
        if cli_args:
            args_dict.update(cli_args)
            
        # Ensure all expected args for GameConfig are present, even if None
        expected_keys = ["log_level", "log_dir", "game_id"]
        for key in expected_keys:
            if key not in args_dict:
                args_dict[key] = None

        args = argparse.Namespace(**args_dict)
        return GameConfig(args)

    # --- Tests for log_to_file logic ---

    @mock.patch.dict(os.environ, {}, clear=True)
    def test_log_to_file_default_behavior(self):
        """With no settings, log_to_file should be True (as dev_mode defaults to False)."""
        config = self.create_game_config(toml_content="")
        self.assertTrue(config.log_to_file)

    @mock.patch.dict(os.environ, {}, clear=True)
    def test_log_to_file_dev_mode_true(self):
        """If dev_mode is true in TOML, log_to_file should be False."""
        toml_content = "[dev_settings]\ndev_mode = true"
        config = self.create_game_config(toml_content)
        self.assertFalse(config.log_to_file)

    @mock.patch.dict(os.environ, {}, clear=True)
    def test_log_to_file_toml_override_true(self):
        """TOML log_to_file=true should override dev_mode=true."""
        toml_content = """
[dev_settings]
dev_mode = true
[logging]
log_to_file = true
"""
        config = self.create_game_config(toml_content)
        self.assertTrue(config.log_to_file)

    @mock.patch.dict(os.environ, {"LOG_TO_FILE": "1"}, clear=True)
    def test_log_to_file_env_var_overrides_all(self):
        """LOG_TO_FILE=1 env var should override TOML settings."""
        toml_content = """
[dev_settings]
dev_mode = true
[logging]
log_to_file = false
"""
        config = self.create_game_config(toml_content)
        self.assertTrue(config.log_to_file)

    # --- Tests for os.makedirs calls ---

    @mock.patch("os.makedirs")
    def test_makedirs_called_when_log_to_file_is_true(self, mock_makedirs):
        """os.makedirs should be called when log_to_file resolves to True."""
        # This TOML content ensures log_to_file will be True (dev_mode is false)
        toml_content = "[dev_settings]\ndev_mode = false"
        config = self.create_game_config(toml_content)
        self.assertTrue(config.log_to_file)
        mock_makedirs.assert_any_call(config.game_id_specific_log_dir, exist_ok=True)
        mock_makedirs.assert_any_call(config.results_dir, exist_ok=True)
        mock_makedirs.assert_any_call(config.manifestos_dir, exist_ok=True)

    @mock.patch("os.makedirs")
    def test_makedirs_not_called_when_log_to_file_is_false(self, mock_makedirs):
        """os.makedirs should NOT be called when log_to_file resolves to False."""
        # This TOML content ensures log_to_file will be False
        toml_content = "[dev_settings]\ndev_mode = true"
        config = self.create_game_config(toml_content)
        self.assertFalse(config.log_to_file)
        mock_makedirs.assert_not_called()

    # --- Tests for Scenario Validation ---

    def test_valid_scenario_is_accepted(self):
        """GameConfig should initialize successfully with a valid scenario factory name."""
        toml_content = '[scenario]\ngame_factory = "wwi_two_player"'
        try:
            self.create_game_config(toml_content)
        except ValueError:
            self.fail("GameConfig raised ValueError unexpectedly for a valid scenario.")

    def test_invalid_scenario_raises_value_error(self):
        """GameConfig should raise ValueError for an unregistered scenario factory name."""
        toml_content = '[scenario]\ngame_factory = "scenario_that_does_not_exist"'
        with self.assertRaisesRegex(ValueError, "Unknown game_factory"):
            self.create_game_config(toml_content)

if __name__ == "__main__":
    unittest.main()
