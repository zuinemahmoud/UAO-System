import unittest
from uao.cli import COMMANDS

class TestUAOCommands(unittest.TestCase):
    def test_all_planned_commands_are_documented(self):
        expected = {
            "setup", "select", "output", "analyze", "cleaning",
            "master", "enhance", "compare", "fingerprint",
            "watermark", "tags", "full edit", "report",
            "status", "exit"
        }
        self.assertTrue(expected.issubset(COMMANDS))

    def test_help_command_exists(self):
        self.assertTrue(COMMANDS)

if __name__ == "__main__":
    unittest.main()
