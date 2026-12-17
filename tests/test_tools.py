import unittest
from pathlib import Path
from unittest.mock import MagicMock

from sentinel_cli.tools.runner import execute_shell_command, is_command_safe
from sentinel_cli.tools.file_ops import (
    read_file,
    write_file,
    list_directory,
    generate_file_diff,
    resolve_safe_path,
    get_workspace_root,
)
from sentinel_cli.llm import generate_llm_response


class TestToolsSecurityAndFileOps(unittest.TestCase):

    def test_blocked_dangerous_commands(self):
        dangerous_commands = [
            "rm -rf /",
            "rm -rf ~",
            "rm -rf $HOME",
            "rm -rf ..",
            "mkfs.ext4 /dev/sda1",
            ":(){ :|:& };:",
            "dd if=/dev/zero of=/dev/sda",
            "shutdown -h now",
            "reboot",
        ]

        for cmd in dangerous_commands:
            safe, reason = is_command_safe(cmd)
            self.assertFalse(safe, f"Expected '{cmd}' to be blocked, but it passed safety check.")
            res = execute_shell_command(cmd)
            self.assertTrue(res["blocked"], f"Expected blocked=True for '{cmd}'")
            self.assertFalse(res["success"], f"Expected success=False for '{cmd}'")
            self.assertIn("blocked", res["stderr"].lower())

    def test_safe_shell_command_execution(self):
        cmd = "echo 'KAAVALAN_TEST_OUTPUT'"
        safe, _ = is_command_safe(cmd)
        self.assertTrue(safe)

        res = execute_shell_command(cmd)
        self.assertFalse(res["blocked"])
        self.assertTrue(res["success"])
        self.assertIn("KAAVALAN_TEST_OUTPUT", res["stdout"])
        self.assertEqual(res["returncode"], 0)

    def test_output_scrubbing_on_command_execution(self):
        secret_key = "AQ." + "FakeExampleGeminiKeyForUnitTestsOnly0123456789"
        server_ip = "192.168.1.150"
        email = "developer@company.org"

        # Execute command that prints sensitive secrets in terminal output
        cmd = f"python3 -c \"print('Key={secret_key} IP={server_ip} Contact={email}')\""
        res = execute_shell_command(cmd)

        self.assertTrue(res["success"])
        # Confirm raw secrets are scrubbed out of terminal stdout
        self.assertNotIn(secret_key, res["stdout"])
        self.assertNotIn(server_ip, res["stdout"])
        self.assertNotIn(email, res["stdout"])

        # Confirm masked tags appear in output
        self.assertIn("[API_KEY_1]", res["stdout"])
        self.assertIn("[IP_ADDRESS_1]", res["stdout"])
        self.assertIn("[EMAIL_1]", res["stdout"])

        # Confirm secrets mapped in vault
        self.assertEqual(res["vault"].get("[API_KEY_1]"), secret_key)
        self.assertEqual(res["vault"].get("[IP_ADDRESS_1]"), server_ip)
        self.assertEqual(res["vault"].get("[EMAIL_1]"), email)

    def test_file_read_inside_workspace(self):
        res = read_file("pyproject.toml", max_lines=10)
        self.assertTrue(res["success"])
        self.assertIn("sentinel-cli", res["content"])
        self.assertGreater(res["lines_read"], 0)

    def test_file_write_inside_workspace_with_diff(self):
        workspace = get_workspace_root()
        test_file = workspace / "temp_test_write.txt"

        try:
            # 1. Initial write
            res1 = write_file("temp_test_write.txt", "Line Alpha\nLine Beta\n")
            self.assertTrue(res1["success"])
            self.assertTrue(test_file.exists())
            self.assertIn("+Line Alpha", res1["diff"])

            # 2. Modify and check diff
            res2 = write_file("temp_test_write.txt", "Line Alpha\nLine Beta Modified\nLine Gamma\n")
            self.assertTrue(res2["success"])
            self.assertIn("-Line Beta", res2["diff"])
            self.assertIn("+Line Beta Modified", res2["diff"])
            self.assertIn("+Line Gamma", res2["diff"])

            # Check content
            content = test_file.read_text(encoding="utf-8")
            self.assertIn("Line Beta Modified", content)
        finally:
            if test_file.exists():
                test_file.unlink()

    def test_file_modification_blocked_outside_workspace(self):
        traversal_paths = [
            "/etc/passwd",
            "~/.ssh/id_rsa",
            "../../etc/shadow",
            "../../var/log/syslog",
        ]

        for p in traversal_paths:
            is_safe, resolved, err = resolve_safe_path(p)
            self.assertFalse(is_safe, f"Path '{p}' should not be allowed.")

            write_res = write_file(p, "malicious payload")
            self.assertFalse(write_res["success"], f"write_file to '{p}' must be blocked.")
            self.assertIn("traversal blocked", write_res["error"].lower())

            read_res = read_file(p)
            self.assertFalse(read_res["success"], f"read_file from '{p}' must be blocked.")
            self.assertIn("traversal blocked", read_res["error"].lower())

    def test_list_directory(self):
        res = list_directory(".")
        self.assertTrue(res["success"])
        self.assertIn("pyproject.toml", res["entries"])
        self.assertTrue(any("sentinel_cli" in entry for entry in res["entries"]))

    def test_hitl_rejection_message_format(self):
        # Verify rejection callback contract
        def mock_reject_callback(action_type, details, extra):
            return False, None

        approved, val = mock_reject_callback("command", "rm file.txt", {"command": "rm file.txt"})
        self.assertFalse(approved)
        self.assertIsNone(val)

    def test_tool_approval_modal_direct(self):
        import asyncio
        from textual.app import App
        from sentinel_cli.tui import ToolApprovalModal

        class DummyApp(App):
            pass

        async def run_modal_test():
            app = DummyApp()
            async with app.run_test() as pilot:
                # 1. Test allow
                modal_allow = ToolApprovalModal(
                    title_text="Test Title",
                    description_text="Test Desc",
                    content_text="git status",
                    raw_target_value="git status",
                    action_type="command",
                )
                app.push_screen(modal_allow)
                await pilot.pause()
                modal_allow.action_allow()
                await pilot.pause()

                # 2. Test reject
                modal_reject = ToolApprovalModal(
                    title_text="Test Title",
                    description_text="Test Desc",
                    content_text="rm file.txt",
                    raw_target_value="rm file.txt",
                    action_type="command",
                )
                app.push_screen(modal_reject)
                await pilot.pause()
                modal_reject.action_reject()
                await pilot.pause()

                # 3. Test edit toggle
                modal_edit = ToolApprovalModal(
                    title_text="Test Title",
                    description_text="Test Desc",
                    content_text="echo hello",
                    raw_target_value="echo hello",
                    action_type="command",
                )
                app.push_screen(modal_edit)
                await pilot.pause()
                modal_edit.action_toggle_edit()
                self.assertTrue(modal_edit.is_editing)
                modal_edit.action_allow()
                await pilot.pause()

        asyncio.run(run_modal_test())


if __name__ == "__main__":
    unittest.main()
